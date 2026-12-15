# Clip-machine

Link plakken → checkt of clippen mag → zoekt de beste stukken → maakt staande shorts (1080x1920) met ondertiteling → schrijft de credits voor de beschrijving.

## 0. Webpagina (telefoon)

- **Telefoon** (Tailscale aan): http://<tailscale-ip>:8765 (het adres: `tailscale ip -4` op de pc)
- **Pc:** http://localhost:8765

Werkwijze:
1. Plak een link: je ziet GROEN, ORANJE of ROOD, met de credits.
2. Kies het aantal clips en tik "Maak clips". Dat duurt 5 tot 10 minuten; de pagina ververst vanzelf.
3. Bekijk en download de clips, en kopieer de beschrijving met de credits.

De webpagina start mee met "Alles starten" (`~/Opstarten/alles-starten.ps1`, stap 5). Er draait maar één klus tegelijk.

De pagina luistert alleen op localhost en het Tailscale-adres, niet op het thuisnetwerk.

## Virale stukken

Veel YouTube-video's hebben de grafiek **"Meest herbekeken"**. De machine haalt die op en kiest alleen uit de zinnen rond de pieken: dat zijn de stukken die kijkers zelf terugspoelen. Heeft een video die grafiek niet, dan kiest Ollama uit de hele tekst.

## 1. Alleen checken of het mag

```
python tools/clipper/toestemming.py <link>
```

| Uitslag | Betekenis | Wat doen |
|---|---|---|
| **GROEN** | Creative Commons-licentie, of de maker schrijft zelf dat clippen mag, of hij staat in `makers.json` | Mag, **met de credits** die erbij staan |
| **ORANJE** | Clip-programma genoemd (Whop, Vyro, …), of de uploader lijkt zelf een herupload | Eerst hun regels lezen / aanmelden |
| **ROOD** | Gewone licentie en nergens toestemming, of de maker verbiedt het | **Niet gebruiken** |

De check kijkt naar:
- de licentie van de video;
- de beschrijving van de video;
- de beschrijving van het kanaal;
- `makers.json`.

Wat de check niet kan zien:
- of er muziek van anderen in de video zit, waardoor Content ID alsnog kan claimen;
- of de uploader de echte maker is. Bij een herupload geeft hij ORANJE.

Twijfel je, gebruik de video dan niet.

`makers.json`: hier staan makers waarvan we zeker weten dat clippen mag. Voeg er alleen een toe met een link naar hun eigen bericht als bron.

## 2. Clips maken

```
python tools/clipper/clipper.py <link>                     # 3 beste stukken (25-55 s)
python tools/clipper/clipper.py <link> --aantal 5
python tools/clipper/clipper.py <link> --van 12:30 --tot 13:15 --titel "he lost everything"
python tools/clipper/clipper.py <link> --toestemming "aangemeld bij hun clip-programma"   # alleen bij ORANJE
```

Stappen:
1. **Toestemming checken.** Bij ROOD stopt het altijd. Bij ORANJE stopt het, tenzij je `--toestemming` met een reden geeft.
2. **Uitschrijven.** De audio wordt uitgeschreven met faster-whisper (whisper-venv, GPU).
3. **Stukken kiezen.** Lokaal kiest Ollama (`qwen3:14b`) de stukken met een sterke hook die ook zonder context te volgen zijn. Ze worden netjes op zinsgrenzen gelegd. Werkt Ollama niet, dan kiest een simpele reserve de stukken met de meeste spraak.
4. **Knippen en staand maken.** Alleen die stukken worden gedownload. Ze worden staand gemaakt, en het beeld volgt het gezicht.
5. **Ondertiteling.** Grote witte hoofdletters, 1 tot 3 woorden tegelijk, met het woord dat gesproken wordt in geel. De titel staat alleen in de eerste 3 seconden in beeld.
6. **Geluid.** Het geluid wordt genormaliseerd naar -14 LUFS.

Uitkomst in `C:/Users/rane/clips/<video-id>/`:

| Bestand | Wat erin staat |
|---|---|
| `clip1.mp4`, `clip2.mp4`, … | De clips |
| `beschrijving.txt` | Met de **credits**. Die moeten altijd blijven staan. |
| `toestemming.json` | Bewijs van de check |
| `keuze.json` | Welke stukken gekozen zijn |
| `woorden.json` | De uitgeschreven tekst met tijden |

De clips staan bewust buiten de repo, zodat er geen video's van anderen op GitHub komen.

**Er gaat niets automatisch online.** Uploaden gebeurt pas na het akkoord van de eigenaar, en altijd op een apart clipkanaal, nooit op de vaste kanalen.

## Regels

- Alleen GROEN, of ORANJE met bewezen toestemming.
- Credits altijd in de beschrijving. Bij Creative Commons is dat verplicht.
- Geen muziekvideo's, films of tv-fragmenten, ook al lijkt de licentie goed.
- Clip-programma's (bv. via Whop) hebben vaak eigen eisen: hashtag, link in bio, minimale lengte. Volg die.
