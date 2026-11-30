# BlackswanVault (@blackswanvault): werkwijze (stand 19 nov 2026)

Dit is het **FOCUS-kanaal** (eigenaar 19 nov avond). Het gaat over zakelijk en economisch nieuws in de stijl van ColdFusion, in het Engels, voor kijkers in de VS.
Planning en ritme staan in `kanalen/PLANNING.md`: elke dag een lange video + een Short als er goed nieuws is (veel bekeken op YouTube, past bij geld/bedrijven/AI/beurs, niet dubbel, bronnen kloppen); anders die dag alleen een Short (eigenaar 20 nov avond; na 4 weken evalueren op kijkduur). Opbouw nieuwsvideo: antwoord binnen 2 min, geschiedenis daarna; titels ±40 tekens.
Sleutel: `YT_WHATIF_REFRESH_TOKEN`.

## Vaste regels van de eigenaar
- **Pakkend beeld (eigenaar 19 nov: "let daar op bij andere video's, maak het wel pakkend voor de mensen"):** geen saaie algemene achtergronden (controller, code op een scherm, lege serverruimte, een console op een tafel) als er iets sprekenders is. Kies het meest opvallende echte beeld dat bij de zin past (officieel artwork/screenshot, persfoto, sterke foto). Grote tekst op een druk beeld altijd met een donkere balk erachter. Controleer elke video met `render3.py --plaat` op saaie of herhaalde achtergronden.
- **Geen claims (eigenaar 19 nov: "doe wat mag volgens YouTube, ik wil geen claims"):** alleen vrije licenties (Wikimedia CC/PD, met vermelding) of eigen AI-beelden (ComfyUI, "AI-generated image" in beeld). GEEN officieel artwork/screenshots van bedrijven of games in de video. Uitzondering (eigenaar 19 nov, keuze B): de thumbnail mag de officiële cover/key art van het onderwerp gebruiken (klein risico; bij een melding alleen de thumbnail vervangen). Verder geen trailers, geen gelekt materiaal, geen nagemaakte game-personages of logo's in AI-beelden. **Volgorde (eigenaar 19 nov, nogmaals):** 1) echte beelden (vrije foto's) als ze goed en pakkend zijn en passen; 2) anders een goede AI-afbeelding; 3) echte video mag ook, maar alleen vrij te gebruiken en van goede kwaliteit (scherp, rustig, niet schokkerig). **Stockvideo (eigenaar 19 nov):** echte, scherpe stockvideo via `stock/mixkit.py` (Mixkit, gratis licentie, geen sleutel nodig; "Video: Mixkit" in beeld). Werkwijze: `python stock/mixkit.py zoek "<term>"` geeft een voorbeeldplaat in `stock/voorbeeld/`; kies, dan `python stock/mixkit.py haal <id> videoN`; in render3 gebruik je `F("v:mk-<id>")` (ook in `fot`/`lijst`). Geen clips met een echt spel of tv-beeld op een scherm. Pexels/Pixabay kunnen ook, maar daarvoor heb je een gratis API-sleutel van de eigenaar nodig (`kanalen/bodycam/zoek_vrije_videos.py`). **Nooit fragmenten uit nieuwsprogramma's** (CNBC, Bloomberg, Fox enz.): Content ID, dus claims. **Geen halve beelden:** niet zo ver inzoomen dat er een half mens of onderwerp in beeld staat, en geen vage of onscherpe foto's. Laat niet meer dan ± 4 zinnen op hetzelfde beeld staan, en gebruik hetzelfde beeld niet 3 keer. Opsommingen: alle regels in dezelfde stijl. Zoek per video eerst echt beeld en video op Wikimedia Commons (ook video's), NASA, Amerikaanse overheid (PD) en vergelijkbare vrije bronnen, vóór AI.
- **Lengte: minimaal 8 minuten** (eigenaar 19 nov: "Ja minimaal 8 min"); vanaf 8 min mag YouTube ook halverwege reclame tonen. Meer verhaal en context, geen opvulling of herhaling.
- **Beeld:**
  - Per zin een beeld dat letterlijk past bij de tekst:
    - persoon: echte foto met naam;
    - bedrijf: gebouw of logo;
    - document: eigen documentkaart;
    - getal: grafiek.
  - Wissel om de 1 à 2 zinnen van beeld, niet sneller. Vooral in de eerste minuut niet te snel.
  - **Geen slechte of schokkerige video's.** Gebruik scherpe vrije foto's (Wikimedia, met vermelding in beeld) of goede AI-foto's die bij de tekst passen.
  - Geen AI-gezichten van echte mensen.
- **Geluid:**
  - Stem `zakelijk-23` op speed 1.0.
  - Zelfgemaakte muziek (`mix.py`), zonder geluidseffecten. **Vast sinds 25 nov (eigenaar: "zo is goed en zet dit vast"): geen beat (geen kick/hi-hat), alleen een heel zachte toon op -42 LUFS onder de stem (-16). Sjabloon: `video10/mix.py`.**
  - Geen hoofdstukkaarten in beeld, geen intro, geen zwaan, geen outro of abonneer-oproep.
- **Tekst:**
  - Alleen bevestigde feiten (`bronnen.md` per video). Schattingen benoemen we als schatting.
  - **Niets twee keer vertellen** (hetzelfde bedrag of feit maar één keer).
  - **Titel noemt altijd zelf het onderwerp** (eigenaar 20 nov: "dat moet ook vaststaan, anders snappen de mensen er niks van"): wie of wat (Black Friday, Bitcoin, SpaceX) + het harde feit/getal + een prikkel. Dus "Black Friday Will Hit $1 Trillion. Here's the Catch", niet "Black Friday Will Break a Record. That's Not Good News".
  - **Getallen in cijfers** in titel, beschrijving en hoofdstukken ($81 billion, 19 million, Day 1), nooit uitgeschreven (eigenaar 20 nov). Alleen in script.txt voor de stem mogen ze uitgeschreven blijven.
  - **Rustige beeldwissels** (eigenaar 20 nov: "komt weer zo druk over"): elk beeld minstens ± 4 s in beeld (korte zinnen samen op één beeld), overgang ± 0,7 s zacht overvloeien.
  - **Uitspraak controleren** (eigenaar 20 nov, "launched" klonk raar): na de stem `check_stem.py` én `woordcheck.py` (Whisper per woord) draaien; elke zin waar Whisper een ander woord hoort (bv. "all fall platforms") opnieuw inspreken met een andere seed, of anders verwoorden.
  - **Grafieken: getal pas als de lijn er is** (eigenaar 20 nov: "zorg dat dit altijd zo blijft"). Een label op een koersgrafiek (-7%, +6%, $262) hangt aan een datum en verschijnt pas als de lijn die datum bereikt (`koers(..., labels=[("2025-05-02", x, y, "-7%", ROOD)])`); zinnummers zijn niet toegestaan (render3 stopt dan). Na elke wijziging van het script: zinnummers in SHOTS opnieuw nalopen (elke tekst moet bij een zin binnen dat beeld horen) en een controleplaat maken (`render3.py --plaat`).
  - **Korte vraag** ("Why?"): 1,2 s stilte ervoor en 1,6 s erna (stem.py).
  - **Clip moet passen bij wat er gezegd wordt**; past geen echte clip, dan liever een AI-beeld dat er in het algemeen bij hoort (eigenaar 20 nov, Zynga met een schreeuwende gamer).
  - **Opsommingen rustig:** elk item een eigen korte zin op een eigen regel in `script.txt`. Die krijgt 0,6 s pauze, en elk item komt apart in beeld.
- **Beschrijving:** 3 zinnen, hoofdstukken, "Not financial advice." en 3 hashtags. Geen streepjes en geen dubbele punten in kanaalteksten.
- **Thumbnail:** andere tekst dan de titel. Letters nooit over het onderwerp. Met `thumb.py`: links grote letters, rechts het onderwerp; logo van het bedrijf erbij (`THUMB_MERK=...`). Thumbnail: officiële cover/key art mag (keuze B, eigenaar 19 nov); in de video zelf niet.
- **Vaste thumbnailstijl (eigenaar 20 nov, markt-video: "zet dit zo vast, dat spreekt mensen aan"):** links zwart verloop met korte regels Impact-letters onder elkaar: onderwerp in wit (bv. NASDAQ), het harde cijfer groot in rood (bv. -13%), en een prikkel in wit die nieuwsgierig maakt, per video anders (niet steeds WHY?; eigenaar 20 nov: "hoeft niet bij elk why, gewoon iets wat mensen nieuwsgierig maakt"; bv. NOT HACKERS., AI DID THIS?); logo linksboven (rond). Rechts een beeld met emotie (bv. trader met hoofd in handen) en, bij koersen, de echte koerslijn in rood eroverheen die eindigt met een stip. Het cijfer op de thumbnail is het echte, harde cijfer (mag scherper zijn dan de titel, nooit overdreven). Script: `video4/thumb_markt2.py <beeld> <regel1> <regel2> <uit.jpg> [regel3]`; voorbeeld `video4/thumbnail-definitief.jpg`.
- **YouTube:**
  - Altijd eerst privé uploaden en via de API het kanaal controleren.
  - Openbaar alleen na een expliciete OK van de eigenaar.
  - AI-label aan (`containsSyntheticMedia`). Na elke wijziging van de status controleren of het nog aan staat.

## Mappen
- **`video1/` (Nvidia, online: https://youtu.be/ioMjKb2_dVI)**
  - `script.txt`: één zin per regel, met `@scene`-markeringen.
  - `stem.py` → `stem.wav` + `zinnen.json`.
  - `check_stem.py`: Whisper-controle.
  - `mix.py`: muziek.
  - `render.py` / `render2.py` / `render3.py`: beeld per zin, als lijst `SHOTS`.
  - `maak_v3.sh`.
- **`video2/` (Anthropic IPO, privé gepland vr 20 nov 15:00: https://youtu.be/5C2MIFhR314)**
  - Zelfde opbouw, plus `slotkoers.py`, dat de slotkoers van dag 1 in het script zet, en `maak.sh` (de hele keten).
  - Controleplaat: `python render3.py --plaat uit.jpg`.
- **`video3/` (GTA 6 / Take-Two):** `bronnen.md`. Wacht op de officiële verkoopcijfers van Take-Two (verwacht uiterlijk 23 nov).
- **`shorts/`**
  - `maak_short.py <videomap> <video.mp4> <zin_a> <zin_b> "<KOP>" <uit.mp4>` maakt een staande Short (1080x1920) uit de lange video. De 16:9-video staat in het midden, met een kop bovenin en grote ondertiteling: hele zinsdelen tot de komma of punt (max. 2 regels, lange zinnen in gelijke delen), blokken zonder overlap en altijd op dezelfde plek (bovenste regel vast), zodat niets op en neer springt (eigenaar 19 nov). De ondertiteling volgt de woordtijden van Whisper op de stem (`woorden.py`, op de CPU). Getallen staan in cijfers (eigenaar: "je mag ook cijfers gebruiken").
  - Kies een stuk van 30 tot 55 s met een haak en een open vraag aan het eind.
  - **Geen # in de titel** (ook niet #Shorts; eigenaar 20 nov). Hashtags alleen onderaan de beschrijving.
  - Voorbeeld: `nvidia-short-1` = zin 0 t/m 9 van video 1.
- **Beelden en geluid** (echt/*.jpg, *.wav, *.mp4) staan **alleen op de pc**, niet in git. `echt/bronnen.tsv` bevat de vermeldingen.

## De videokaart delen
- Er is maar één videokaart.
- Zolang `~/gpu-bezet.lock` bestaat, start `tools/keten_bewaker.py` geen Sleep-keten.
- Sleep Archives en NOIRTRACES staan op pauze (taak "Sleep Archives bewaker" staat uit).
- **Stem blijft zakelijk-23 (eigenaar 20 nov):** proeven met ontworpen stem E, eigen opnames 'Yessssssaaasss' (eigen-stem-swan) en 'Trrr' (eigen-stem-trrr) gemaakt (`stemproef/`); eigenaar: "ik laat het zo met de stem die ik al had". De eigen opnames staan alleen op de pc (`~/vox-lux-stemmen/`).
- **Thumbnailstijl v2 (eigenaar 20 nov avond, na vergelijking met 12 grote kanalen; vervangt de 3-regelstijl voor nieuwe video's):** 2 korte regels, samen ± 4 woorden (groot rood getal/woord + witte prikkel, bv. `$700B` / `FOR WHAT?`); rechts een gezicht van voren met emotie, uitgeknipt met licht randje (bekend persoon uit het verhaal als er een vrije foto is, anders eigen AI-gezicht of eigen AI-robot; nooit een plaatje van internet); letters nooit over het gezicht; lichter en feller. Script: `video6/thumb_v2.py <achtergrond> <gezicht> <regel1> <regel2> <uit.jpg>`; voorbeeld `video6/thumbnail-definitief.jpg` (eigen AI-robot, eigenaar koos C).

## VASTE WERKWIJZE NIEUWSKANALEN (eigenaar 21 nov 2026: "voor sleep kun je best vooruit werken, maar voor swan lijkt het me lastig als je echt live nieuws wilt brengen")
Geldt voor BlackswanVault en Geldverhaal (Sleep Archives mag wél ver vooruit).
1. Nieuwsvideo's hooguit 1-2 dagen vooruit maken (zelfde dag of dag ervoor); nooit een week op de plank.
2. Elke ochtend kiezen de wachters het onderwerp (nieuwswacht 08:00, swan_yt_wacht 08:10, nl_wacht 08:20; seintje bij grote hype).
3. Dagen zonder groot nieuws: reservevideo's die niet verouderen (RAM, Costco, Intel, ...) — die mogen wél vooruit.
4. Shorts op dezelfde dag als de lange video.
5. Toch al vooruit ingepland nieuws: de avond ervoor actualiteitscheck (koersen veranderd? slotzin/titel aanpassen).
Eigenaar opent dagelijks Claude voor onderwerp en akkoord; zonder Claude maakt de pc geen nieuwe nieuwsvideo.

## Vaste dagen en Shorts (eigenaar 23 nov 2026, avond)
- Uploaden op **ma, wo, za**: lange video 15:00 NL, Short 17:00 NL.
- De Short krijgt een **eigen, apart hype-onderwerp** (niet geknipt uit de lange video van die dag), zodat er twee nieuwsonderwerpen per dag zijn.
- Geen goed onderwerp = dag overslaan (geen slechte video's).

## Studio-regels (28 nov 2026, uit Ask Studio; zie STUDIO-ADVIES.md, elke maandag bijgewerkt door de automaat)
- **Volledig automatisch (eigenaar 28 nov: "wel helemaal automatisch"):** taak `blackswan-automaat` kiest bij hype zelf onderwerp, maakt video/Short, uploadt privé met publishAt en stuurt een ntfy-seintje (`tools/doodle_seintje.py aankondig <id> <mp4> "<titel>" swan`, met Nee-knop). Geen reactie = vanzelf online. Geen OK meer nodig. Log: `AUTOMAAT-LOG.md`.
- **Tijd:** lange video 17:00 NL, Short 18:30 NL (venster 17-19 NL werkt het best). Niet 's avonds laat of 's ochtends.
- **Onderwerp:** verhalen over techbedrijven en hun leiders (Nvidia/Jensen, AI-bubbel, datacenters, "smart money" dat uitstapt) boven breed macronieuws (Black Friday, inflatie).
- **Lange video, eerste 10 s:** meteen de kernvraag + bewijs of citaat in beeld. Geen logo, geen aanloop.
- **Short, seconde 0:** scherpe stelling + beweging + ondertiteling vanaf frame 1; doel ≥ 65% bleef kijken. Liefst een hard contrast ("$100B spent. $3B earned.").
- **Thumbnail v3** (vervangt v2 voor nieuwe video's): donkerblauw/antraciet verloop met vignet i.p.v. vlak zwart; één accentkleur alleen voor het signaalwoord; 2-3 woorden die de titel aanvullen (niet herhalen), iets ruimer lettertype; gezicht close-up met oogcontact of duidelijke emotie en randlicht; GEEN logo linksboven; onderwerp reikt over het midden, tekst er strak naast. Bouw op `video6/thumb_v2.py` → `thumb_v3.py`.
- **Titel:** kort (± 40 tekens), spanning of vraag, menselijk verhaal ("The Man Who Built NVIDIA Just Walked Away" had 8,4% CTR).
- **Ask Studio 28 nov nacht (aanvulling):**
  - **Thumbnailbeeld moet het verhaal vertellen:** bij een koersval geen opstijgende raket zonder meer, maar een dalende rode lijn of een bezorgd gezicht erbij. Eén onderwerp, niet drie (geen Trump + Huang + grafiek). Max 3-4 woorden, niet tegen de rand.
  - **Short, eerste 2 s:** geen cijferborden of tekstplaten en geen "Did you know..."; begin met actie of een beeldschok (GTA 6-Short 80% bleef kijken, Black Friday met cijfers 28,6%).
  - **Einde van elke video en Short:** een prikkelende stelling of keuzevraag, in de stem én in beeld (1 reactie in 7 dagen).
  - **Nooit na 20:00 NL publiceren** (er ging er een om 23:09 online).
- **Ritme volgens Ask Studio (eigenaar 29 nov: "doe gewoon wat studio zegt"; vervangt "elke dag lang bij goed nieuws"):** 1-2 lange video's per week op do en/of zo 17:00, alleen het grootste nieuws. 3-4 Shorts per week op di/vr/za 18:00; hype van vandaag mag om 13:00. Nooit na 20:00.

- **Ask Studio 30 nov (aanvulling):**
  - **Lange video nooit met een datum beginnen** ("On Thursday November 19th..."): kernbelofte in de eerste 5-15 s (Anthropic/Take-Two: 58% na 15 s).
  - **Lange video eigen titel en thumbnail**, anders dan de Short, met een analyse- of mysterie-insteek (Jensen/Trump lang: 0,53% CTR). Titel onder 50 tekens.
  - **Thumbnailtekst = de schok, niet de titel** ("$135 / BROKEN" in plaats van "SPACEX -40% / BELOW IPO PRICE"); gezicht van de sleutelfiguur, geen generieke AI-chip of losse raket.
  - **Short over hetzelfde onderwerp ±24 uur na de lange video**, niet op hetzelfde moment.
  - **Focus:** Nvidia/Jensen, AI-bedrijven, chips (ASML/TSMC) boven retail en macro (Black Friday-Short 25% bleef kijken, Jensen-Short 129,7% bekeken).

- **Tekstregels alle kanalen (eigenaar 29 nov):** titel zonder #, beschrijving en TikTok-tekst kort (max 300 tekens) met 3-5 hashtags. Zie `kanalen/TEKST-REGELS.md`; `tools/youtube_upload.py` bewaakt het.
