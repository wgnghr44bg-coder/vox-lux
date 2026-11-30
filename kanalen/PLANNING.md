# Planning van alle kanalen (eigenaar 19 nov 2026)

Op de website staat het paneel **Planning alle kanalen**, met deze week en volgende week:
https://wgnghr44bg-coder.github.io/vox-lux/status/
De website wordt elk half uur bijgewerkt door `tools/dashboard_bijwerken.py`, dat `tools/kanalen_planning.py` gebruikt.

## Vaste ritmes

| Kanaal | Hoe vaak | Wanneer (NL) | Sleutel |
|---|---|---|---|
| **Sleep Archives** (@sleeparchiveshistory), **1x per week** (eigenaar 23 nov: "sleep gewoon elke week aanhouden, focus op doodle"), bewaker AAN, maakt alleen 's nachts (22:00-08:00) | **zo** (eigenaar 29 nov) | 21:00 | `YT_REFRESH_TOKEN` |
| **NOIRTRACES** (@noirtraces), **OP PAUZE** | (straks 1x per week) | vr 21:00 | `YT_KANAAL=altena` (`~/.yt-altena.json`) |
| **Market Doodle** (@marketdoodle), **FOCUS** (eigenaar 22 nov avond) | What If (getekende poppetjes): **om de dag een lange video (min. 8 min) + Short over hetzelfde onderwerp; de dag ertussen een losse Short over een nieuw onderwerp** (eigenaar 25 nov; elke keer een nieuw onderwerp; rond 22 dec evalueren). Stem 180 woorden/min. Alles eerst laten zien, uploaden pas na OK | 17:00 NL (11:00 New York), nog te bevestigen | `YT_REFRESH_TOKEN_ALTERAQON` |
| **BlackswanVault** (@blackswanvault), geen focus meer (22 nov) | elke dag een lange video + een Short als er goed nieuws is (veel bekeken op YouTube, past bij geld/bedrijven/AI/beurs, niet dubbel, bronnen kloppen); anders die dag alleen een Short (eigenaar 20 nov avond; na 4 weken evalueren op kijkduur) | lange video 17:00, Short 19:00 (26 nov: Studio-piek 19-20 u, eigenaar akkoord) | `YT_WHATIF_REFRESH_TOKEN` |

Alteraqon (@alteraqon) is gestopt.

**Ask Studio 28 nov nacht:** de tijden blijven (Market Doodle short 17:30 + za lang 17:00; BlackswanVault lang 17:00, Short 18:30, nooit na 20:00; Sleep za 21:00). Market Doodle: lange video voortaan proef 3-4 min. Max 1 upload per dag per kanaal (behalve za bij Market Doodle). Studio-advies per kanaal: `kanalen/marketdoodle/STUDIO-ADVIES.md`, `kanalen/blackswanvault/STUDIO-ADVIES.md`, `stories/STUDIO-ADVIES.md`.

**Ask Studio 30 nov (wekelijkse ronde):** Market Doodle shorts voortaan **ma-vr 16:30 NL, zo 14:00**; za lange video 17:00 + short 17:30 (brug met cliffhanger). BlackswanVault blijft lang do/zo 17:00, Shorts di/vr/za 18:00; een Short over hetzelfde onderwerp als de lange video pas ±24 uur later. Sleep Archives zo 21:00 (Studio: zondagavond sterkst). Odd Little Towns: tijden blijven tot er 3-4 weken kijkersdata is. Details en "Vaste lessen": STUDIO-ADVIES.md per kanaal.

## Waar de planning staat

- **Sleep Archives**: in `stories/<map>/planning.txt`, op de regel `datum`.
  - Alleen za (eigenaar 19 nov avond: "focus op swan, elke week 1 video voor sleep en noir"). Alle datums zijn omgezet.
  - `tools/routine_lokaal.py` en `tools/hype_wacht.py` gebruiken alleen za. `tools/keten_bewaker.py` wacht zolang `~/gpu-bezet.lock` bestaat (een keten van een ander kanaal gebruikt de videokaart).
- **NOIRTRACES en BlackswanVault**: in `kanalen/PLANNING-KANALEN.json`, met per video `kanaal`, `datum`, `tijd`, `titel`, `stand` en `youtube` (het video-id, zodra hij er staat).
  - Wat al op YouTube staat, haalt de website er zelf bij.
  - Gebruik voor `stand` een van: `onderwerp kiezen`, `script klaar`, `wordt gemaakt`, `gepland` of `online`.

## Inspelen op hype

- **Sleep Archives**
  - Feestdagen en jaardagen krijgen de laatste za-plek op of vóór de dag zelf.
  - De hype-wachter (elke dag om 08:30) laat zien welke slaapvideo's bij grote kanalen nu groeien. Zo'n onderwerp schuift naar voren.
- **NOIRTRACES**
  - Eerst de bekendste zaken (eigenaar 19 nov). De volgorde staat in `kanalen/PLANNING-KANALEN.json` onder `noir_volgorde`.
  - Komt een zaak in het nieuws (nieuwe docu, ontdekking, jaardag), dan schuift die naar de eerstvolgende vrijdag.
- **BlackswanVault**
  - Een kalender met bekende momenten (kwartaalcijfers van grote bedrijven, rentebesluiten, Black Friday, CES).
  - Een nieuwswacht: `tools/nieuwswacht.py` (Taakplanner "BlackswanVault nieuwswacht", 08:00, 12:00, 15:45 en 20:00). Hij leest koersen en de koppen van CNBC, MarketWatch, BBC en NYT, schrijft `stories/nieuws.json` (paneel op de website) en geeft bij GROOT een seintje in `stories/ROUTINE-LOG.md` én via ntfy op de telefoon ("Grote hype: BlackswanVault - Short" of "- Short + lange video", 26 nov).
  - Bij echt groot nieuws (crash, CEO weg, overname, schokkende cijfers): vraag de eigenaar en maak de video binnen 2 tot 3 dagen.
  - Is er geen groot nieuws, dan gaat er een reservevideo online (een tijdloos bedrijfsverhaal).

## Vaste regels

- Altijd eerst **privé** uploaden en via de API controleren dat de video op het goede kanaal staat (`snippet.channelTitle`).
- Openbaar zetten of een publicatietijd instellen mag alleen als de eigenaar het goedvindt.
- Controleer na elke wijziging van de status via de API of het AI-label (`containsSyntheticMedia`) nog aan staat.
- Na elke wijziging: `kanalen/PLANNING-KANALEN.json` en/of `planning.txt` bijwerken en opslaan via `tools/gitveilig.py` (`bewaar`).

## BlackswanVault: kwaliteit (eigenaar 19 nov avond, na de Nvidia-video)
- Geen schokkerige of onscherpe video's op de achtergrond. Gebruik een scherpe echte foto, of een goede AI-foto die past bij de tekst. Een echte video mag alleen als die er professioneel uitziet.
- Niets twee keer vertellen: hetzelfde bedrag of feit maar één keer uitspreken (in de Nvidia-video kwam de omzet van $115,8 miljard twee keer voor).
- Opsommingen rustig: elk item een eigen korte zin (eigen regel in script.txt), met 0,6 s pauze erna, en elk item apart in beeld (eigenaar 19 nov avond).

## Shorts (BlackswanVault, eigenaar 19 nov avond: "Shorts ook")
- Van elke lange video 2 à 3 Shorts van 30 tot 55 s, met `kanalen/blackswanvault/shorts/maak_short.py` (zie `kanalen/blackswanvault/README.md`).
- Verspreid ze over de dagen na de lange video. Koppel elke Short aan de lange video ("Gerelateerde video").
- Ook Shorts gaan eerst privé online; openbaar alleen na OK van de eigenaar.
- Online: `anthropic-short-1` (zin 0 t/m 14, 54 s, kop "BIGGEST IPO EVER.", CapCut-stijl ondertitels): https://youtube.com/shorts/Lnkr1eh77Dg (20 nov).
- Online: `nvidia-short-1` (zin 0 t/m 9, 43 s, kop "$1 TRILLION GONE."): https://youtube.com/shorts/5ukyRWt9qUw (19 nov). De koppeling naar de lange video staat in de beschrijving; "Gerelateerde video" stelt de eigenaar in Studio in (kan niet via de API).
