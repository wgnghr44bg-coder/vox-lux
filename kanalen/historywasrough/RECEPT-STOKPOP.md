# History Was Rough — recipe for the new style (owner, 13 Dec 2026: "ik wil dat dit kanaal nu meegaat")

This recipe REPLACES the old funny-shorts style. RECEPT.md is now history and no longer used.


**NIEUW HISTORY-KANAAL (eigenaar 14 dec):** het oude kanaal is verwijderd (0 weergaven). Het nieuwe kanaal History Was Rough staat onder het Market Doodle-account (xrman8787): id UC2UF5t6W2MPR9aRyDWvTIOA, token ~/.yt-historyrough.json (refresh_token + YT_CLIENT_ID/SECRET). Upload via `YT_REFRESH_TOKEN=<token uit dat bestand> python tools/youtube_upload.py ...` en controleer vóór openbaar zetten dat channelId == UC2UF5t6W2MPR9aRyDWvTIOA. Nooit het Market Doodle-token gebruiken. Nog steeds: niets online zonder akkoord van de eigenaar.

## Channel
- YouTube **History Was Rough**, channel ID `UC2UF5t6W2MPR9aRyDWvTIOA`, token `~/.yt-historyrough.json` (with `YT_CLIENT_ID`/`YT_CLIENT_SECRET`).
- Before anything goes public, check via the API that `snippet.channelId == UC2UF5t6W2MPR9aRyDWvTIOA`.
- The channel is verified, so long uploads, custom thumbnails and related videos all work.
- Branding was set on 13 Dec: banner, description and keywords. The profile picture stays as it is (owner's choice). The old knight short was deleted.

## Rhythm (owner, 13 Dec: "history naar 2x lang")
- **Long videos: 2 per week, Wednesday 18:00 and Sunday 18:00 NL**, 25-35 min (aim for 30), landscape 1920x1080.
- **Shorts: 3 per week, Mon, Tue and Fri at 20:00 NL**, vertical 1080x1920, 45-70 s.
  - **Same era, own topic (owner, 14 Dec):** the shorts of a week share the ERA of that week's long video (Vikings, Middle Ages, Egypt, Rome ... whatever has hype), but each short is its OWN complete story, NOT a clip or continuation of the long video. Example: long = "Why Life in the Middle Ages Was Worse Than You Think"; shorts = a strange medieval job, a medieval law, a famous medieval person.
  - Each short gets the long video of the same era as its 'Related video' (tools/gerelateerd.py), and the description says "Full video: <link>", so a viewer of the short can go straight to the long video about that period.
  - Picking the era: the hype measurement decides the era (top-10 median of the last 14 days + HYPE-NU.md); within that era, each short topic is chosen separately for its own hook.
- **Production:** Mon+Tue for the Wednesday video, Thu+Fri for the Sunday video.
  - Day 1: script, voice, images and music.
  - Day 2: render, checks and upload (private + publishAt), plus the shorts.
- **First long video: Wed 16 Dec 2026 18:00.** Topic: *The Arab Who Watched the Vikings* (Ibn Fadlan, 921-922, Baghdad → Khwarazm (winter) → Volga Bulgars → the Rus). This extends test geschiedenis/proef-volga2.

## Style (owner approved on 13 Dec)
- **Images:**
  - Our OWN stick figures, drawn in code: round white head, dot eyes, thin ink lines, simple tunic.
  - Headwear and beards show who is who: turban, Viking helmet WITHOUT horns, knight's helmet, crown, hood.
  - Ink lines 'boil' slightly (8x per second) for a hand-drawn feel.
- **Backgrounds:** ComfyUI Z-Image (free, local). Prompt base:
  > hand-drawn storybook illustration, thin dark ink outlines, muted earthy watercolor colors, soft cream paper texture, simple flat shading, wide 16:9 composition, empty foreground ground area for characters, no people, no animals, no text, no letters

  Tense scenes use cold, dark colours.
- **Maps:** drawn in code on parchment, with a route as a red dotted line, a walking figure at the head of the route, and handwritten labels (Segoe Print Bold).
- **Motion:**
  - Figures walk, gesture, write, get startled, shiver and blink.
  - The camera pushes or pans slowly.
  - Snow or wind effects, labels with an arrow, and a soft 0.25-0.6 s transition between scenes.
- **Engine:** start from `geschiedenis/proef-volga2/anim.py`. In the first run, turn it into a reusable module `tools/stokpop/` with:
  - poppetje(), hats, kaart(), sneeuw(), label() and camera();
  - scene templates: walk in, talk/point, write, trade, sail, startle, look around.
  - Never use Wan or other AI video clips.
- **Voice:** the OWNER'S OWN voice, `stem-eigen/eigenaar/detective-ref.wav`.
  - Ref text: "Detective. Interesting. Because we have security footage showing your vehicle arriving at the victim's apartment just after."
  - Settings: OmniVoice seed 7, speed 0.85, pause 600/1000/600 ms.
  - The voice stays **EXACTLY THE SAME** in tense parts: no slowing down, no lower pitch, no darkening (owner, 13 Dec).
- **Music** (made with tools/comfy/muziek_ace.py, free):
  - Calm track: lute/cello folk underscore.
  - Tense track: low cello ostinato, deep drums, wind.
  - In tense parts, crossfade to the tense track over about 1.5 s, then back to calm afterwards.
  - Music sits about 16 dB under the voice; final mix -14 LUFS.

## Structure of a long video
1. **Hook (0-30 s):** the strangest or most exciting moment, then the promise.
2. **Chapters of 3-5 min**, each ending on an open question.
3. **Something new every 30-60 s:** a map, a character, a figure, or a mood switch with the music.
4. **The most exciting part at about 2/3 of the video.**
5. **Ending with a twist**, plus a question for the comments.
6. **Facts:** only real facts, with sources in the description. Where the evidence runs out, say so ("we don't know"). The title may be exciting; the content must not be made up.

## Titles and thumbnails
- **Title:** a find, place or person plus a mystery or extreme, under 50 characters. Example: "The Arab Who Watched the Vikings".
- **Thumbnail:**
  - one stick figure with a clear emotion;
  - one big object (ship, treasure, frozen beard);
  - at most 3 words;
  - sketched background.

## Hype
Pick topics that tie in with what is happening now:
- new archaeological finds in the news;
- the season (Jan: Vikings in winter / Yule);
- films, series and games;
- what is working for small channels (see kanalen/NICHE-ALLES.md).

Next topics:
1. How Vikings Survived the Darkest Winter
2. A Year in the Life of a Medieval Peasant

## Upload
- Upload private with publishAt, with the AI label (containsSyntheticMedia) and a thumbnail.
- Description: chapters, sources, and "The illustrations are made for this channel".
- Use tools/gitveilig.py to commit.
- Log every run in kanalen/historywasrough/AUTOMAAT-LOG.md.

## Getting better with every video (same as the other channels)
- **Before each video:**
  - Run the hype check: what is working NOW for small channels and in the news (see Hype).
  - Read kanalen/historywasrough/STUDIO-ADVIES.md and the latest figures for our own videos: views, CTR, average view duration, where people drop off.
- **Choose each new video with that in mind:**
  - Take titles, thumbnails, hooks and pacing from what worked.
  - Drop what didn't. Write it down in STUDIO-ADVIES.md, with the figures.
- **Never the same:**
  - Every video needs a new topic, a new hook and a different title shape.
  - Use the gelijkwachter after the upload.
  - Use the kijkerstest before the upload.
- **Monday Studio round:** Ask Studio about History Was Rough as well, and add the advice to STUDIO-ADVIES.md.
- **No repeated images or props**
  - Owner, 13 Dec: things must not keep coming back, the way the same phone kept appearing at Doodle.
  - Keep a list in kanalen/historywasrough/GEBRUIKT.md for every video: backgrounds, props, poses/actions, openings, jokes and endings.
  - Nothing from the previous 5 videos may come back, unless the story really needs it, such as the same character in a sequel.
  - Within one video, the same background or action may appear at most twice.
  - Always make new backgrounds; never reuse backgrounds from earlier videos.
  - After rendering, the gelijkwachter compares frames and the script with earlier videos. Too similar means change it first.

## First sentence = the strongest fact (owner, 13 Dec: "is deze short pakkend")
- The first sentence of every video and short is the most surprising fact or the contradiction.
  - Example: "This Viking saw America five hundred years before Columbus, and he refused to set foot on it."
- Never open with a year, "once upon a time", "in the year..." or background. Background comes after the hook.
- The first image must move or change within 1 second.
- Shorts end with a question for the viewer ("Would you have gone ashore?"). Long videos end with a twist plus a question.
- Before the voice is made, check: would someone who knows nothing about this keep watching after sentence 1? If not, rewrite it.

## Topics people already know (owner, 13 Dec: "bekende titels met hype ... ik weet niet wie bjarni is")
- The title and the first sentence ALWAYS contain something viewers already know:
  - famous people: Columbus, Cleopatra, Napoleon, Genghis Khan, Julius Caesar, Ragnar/Vikings;
  - famous events and things: Titanic, the pyramids, the Black Death, Pompeii, the Romans, the Middle Ages;
  - current hype: films, series and games such as Vikings/Valhalla, Gladiator, The Last Kingdom, Assassin's Creed, plus news finds.
- An unknown person (such as Bjarni or Ibn Fadlan) is NEVER the title. Show them through something famous:
  - "The Viking who beat Columbus to America";
  - "The real man behind The 13th Warrior".
- Before choosing a topic, check that the famous name or thing has high search volume NOW: YouTube search and HYPE-NU.
  - Choose the topic with the biggest known name plus a surprising twist.

## Hype measurement 13 Dec 2026 (shorts, last 30 days, YouTube API)
Median views of the top 15:

| Topic | Median views |
|---|---|
| Titanic | 3.1M |
| Napoleon | 2.4M |
| Roman Empire | 1.0M |
| Cleopatra | 344k |
| Vikings | 172k |

- New hype: Blue Eye Samurai season 2 trailer (Netflix), new Pompeii finds in the news, and "Titanic sails again".
- **Shorts:** use the big names (Titanic, Napoleon, Rome) more often. Vikings work for the long videos (niche scan) but are weaker as shorts.
- **Measure:** YouTube search API quota is 100 units per search. Spread searches out, or use yt-dlp search (tools/niche_scan_breed.zoek) plus videos.list.

## Shorts: full screen, no borders (owner, 13 Dec 2026)
- The image fills the WHOLE 1080x1920 screen.
- NO blurred bars, NO landscape strip in the middle, NO borders around the image.
- Make shorts natively vertical:
  - generate the backgrounds in portrait (Z-Image 768x1344 or 720x1280);
  - lay out the figures, maps and camera for 9:16.
- Never use the old method (landscape video on a blurred background).
- Title and subtitles sit ON the image, with a dark outline so they stay readable.

## More detail: SHOW what happens (owner, 13 Dec, after the Titanic short)
"Er mag wel wat meer details in en wat meer in beeld laten zien van wat er speelt."
- **Never just one figure standing in a background.** Every scene shows the action the voice describes.
  - Several figures: crew, passengers, onlookers, each with their own pose and emotion.
  - The events themselves: iceberg, ship breaking, lifeboats being lowered, people in the water, rescue.
  - Props: chairs, bottles, ropes, lanterns, weapons, coins, food, and so on.
- **Each sentence gets its own image or action.** If the voice says "he threw deck chairs", show deck chairs going overboard and splashing into the water.
- **Small extra details:** breath in the cold, splashes, sparks, smoke, falling objects, stars or snow, background figures moving.
- **Tense moments:** more movement and more figures (panic, running, pointing).
- **Prompts:** ComfyUI backgrounds may now also contain the scene itself (a sinking ship, an iceberg, a full lifeboat seen from afar). Our stick figures are the main characters in front of them.
- **Check before upload:** look at a still from every sentence. Can you tell WHAT is happening without sound? If not, add more.

## Long videos: NO subtitles (owner, 14 Dec: "bij de lange video's hoeven net zoals bij de rest van de andere kanalen geen ondertiteling bij")
- Long videos get no burned-in subtitles and no on-screen title, the same as the other channels. Only the picture (plus map labels where needed).
- Subtitles stay ONLY for shorts.
- **No chapter titles on screen** (owner, 14 Dec): no "Chapter 1", "Chapter 2" or chapter-name cards in the picture. Chapters exist ONLY as timestamps in the description. A new chapter is shown with a new scene/background and a music change, not with text.

## Shorts: title and subtitles (owner, 13 Dec)
- **Title:** shown only in the first ~3 seconds (fading out at 2.8-3.3 s), never for the whole video.
- **Subtitles:** the same as Market Doodle.
  - UPPERCASE, Segoe UI Bold 58, white with a black outline of 6, at y=1600.
  - At most 4 words at a time; the word being spoken turns yellow (255,214,64).
  - Word timings come from faster-whisper (whisper-venv) on the voice.
  - Example: kanalen/historywasrough/short-napoleon/anim.py (ondertitel/titel).
- **What is said must also HAPPEN in the image** (owner, 13 Dec: "moet hij niet in de koets zitten").
  - Check every sentence against its frames. If the voice says "he ran for his carriage, rabbits jumped in after him", then the viewer must see him get in and sit inside, and see the rabbits jump in.
  - Use binnen_raam() in short-napoleon/anim.py to show figures inside a vehicle or building.
- **No floating text in the image** (owner, 13 Dec): no labels such as "HUNDREDS", "food?" or names. Only the title in the first 3 s and the subtitles.
- **Objects really sit IN the hand** (owner, 13 Dec, about the whip): compute the hand position with hand() (the same maths as poppetje), and let objects (whip, bottle, book) start exactly there and move along with the arm. Check with a zoomed-in still.

## REQUIRED CHECK BEFORE SENDING (owner, 13 Dec: "Zet daar controle op dat alles zo goed loopt")
Every animation (short and long) has these checks built in, following the pattern in short-napoleon/anim.py. Nothing goes to the owner until all of them pass:
1. **Ground check (automatic):**
   - Every scene has a GROND polygon: the floor, deck, raft or grass where people can stand.
   - Every placed figure calls staat(scene, x, y, name).
   - On a render with errors the script stops with exit code 2 ("CONTROLE FOUT"). Nobody stands on water, in the air or on a roof.
   - Measure the polygons with a grid image (raster) of the background.
2. **Check sheet (python anim.py --blad):** one image per sentence with the sentence underneath. Go through EVERY sentence:
   - Does what is said visibly happen? (getting in, jumping, drinking, the reason)
   - Are objects in the hand (hand())?
   - Is there no floating text?
   - Are no figures cut off?
   - Is the full screen used with no borders?
3. **Zoomed stills** of hands, feet and important actions.
4. Only then send it to the owner. Nothing goes online without "ja" from the owner.
5. **Owner's eye check (owner, 13 Dec: "zorg dat niet meer gebeurt dat er controles komen"; the owner should NOT have to find errors).** Before sending, look at zoomed frames at phone size of:
   - **Every self-drawn object:** does it look like what it should be? A cage is a wooden crate with a lid, bars and depth, not a flat block. A whip is in the hand.
   - **Every background object we change or draw on:** it stays complete. No flat colour blocks over a carriage, house or ship. Draw openings, doors and windows so the object stays whole, then draw it closed again.
   - **Overlap:** figures do not overlap props (feet through a crate, arm through a wall).
   - **This list of earlier owner remarks:**
     - standing on water;
     - floating whip;
     - floating text;
     - carriage half gone;
     - flat crates;
     - not getting into the carriage;
     - border around the image;
     - title on screen too long.
   - Fix everything you find yourself first. Send only when you would not have any remarks yourself.

## REQUIRED TOOLKIT: tools/stokpop/controle.py (owner, 13 Dec)
Every new History video (short and long) uses `from stokpop.controle import Controle, hand`. See the example in short-napoleon/anim.py.

**Automatic checks.** The render stops with exit 2 and the video may NOT be sent while any of these fail:
- someone is not on the ground (C.grond and C.staat);
- text is outside the image or too close to the edge (C.tekst), and subtitles are too wide;
- a figure is partly out of frame (C.figuur);
- the image is almost still for more than 6 s.

**After that:**
- Look at the check sheet (C.controleblad).
- Go through NA_TE_LOPEN (the list in controle.py), zoomed in at phone size.

The automatic checks were tested on 13 Dec: they catch the old mistakes (title too wide, Napoleon on the water, figure out of frame).

## Description: short, like Market Doodle (owner, 13 Dec)
- Shorts:
  - 1-2 sentences: the strongest fact plus a question with 👇;
  - "Watch next: <link>" when there is one;
  - then 3-4 hashtags.
- No long source text in shorts. Keep sources in the long videos (briefly).

## Description of LONG videos (owner, 13 Dec: "Lange video's is beschrijving anders ja")
Like the big history channels (Kurzgesagt, Kings and Generals):
1. **2-3 sentences:** the hook (strongest fact) plus what you will see. Put the most important search words in the first line.
2. **Chapters:** "0:00 Intro" followed by one chapter for every 3-5 minutes, with a short, catchy chapter title.
3. **Sources:** 3-6 real sources, kept short (book/author/year or museum/website). Add "Where the evidence runs out, we say so."
4. **"Watch next"** with a related video or short.
5. **"The illustrations are made for this channel."** plus 3-5 hashtags.
- **Checked against Kings and Generals (4.2M subs), 13 Dec** (video tlODYUe1eLo, 4,100 characters). Their order is:
  1. one LONG paragraph packed with search words (people, places, battles);
  2. links to related videos and playlists;
  3. credits (script/voice/music);
  4. 20 chapters with catchy titles;
  5. "Sources:" with ONE link to a document holding the source list;
  6. 3 hashtags.
- **For us:** the first paragraph is longer (4-8 sentences, full of names and places) instead of 2-3 sentences. Keep the sources short in the description itself; there is no separate document yet.
- **Better example: channels with drawn figures (checked 13 Dec):**
  - **History Matters** (1.9M; simple drawn figures, CLOSEST to our style):
    - ONE paragraph of 4-6 sentences that asks the big question ("So why did he...?");
    - then "watch this short and simple animated history documentary";
    - Patreon names;
    - 9 chapters;
    - no source list.
  - **OverSimplified** (9.7M; cartoon figures): sponsor, merch, socials, Patreon, 39 chapters.
  - **Sam O'Nella** (4.8M; stick figures): mostly announcements plus a link to the source text.
- **OUR FORMAT FOR LONG VIDEOS = History Matters style:**
  1. one question paragraph (4-6 sentences, names and places, ending with the big question);
  2. chapters;
  3. "Sources:" with 2-4 short entries;
  4. "Watch next";
  5. "The illustrations are made for this channel.";
  6. 3 hashtags.

## Thumbnail title style: own house style (owner, 14 Dec: "lijkt veel op sleep")
- NOT the Sleep style (block letters, white plus yellow, thick black outline, top left).
- History uses `papier_titel()` in nieuw-kanaal/maak.py:
  - handwritten ink (Segoe Print Bold) on a torn piece of parchment, slightly tilted (-4°);
  - first line in black ink, punchline in red with a red underline below it.
- Shorts get NO thumbnail (owner, 14 Dec).
- **OWNER'S CHOICE, 14 Dec: title style A + profile picture 3.**
  - **Title style A** replaces the parchment style:
    - a slanted RED banner (178,28,30) with a black outline;
    - WHITE Impact letters with a thin black outline;
    - below it, the punchline in YELLOW Impact on a slanted BLACK block;
    - top left, rotated 2°.
  - **Profile picture 3:** red wax seal with "HWR" in gold handwriting on parchment.
  - Code: `stijl_a()` and `prof_3()` in nieuw-kanaal/keuze.py.
