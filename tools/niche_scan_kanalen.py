"""Wekelijkse niche-scan voor ALLE vier de kanalen, Shorts én lange video's (eigenaar 29 nov 2026: "ja, ook voor lange video's").

Per kanaal een paar niches. Per niche: video's van de laatste 14 dagen (VS, Engels), gesorteerd op weergaven. Gemeten:
  vraag  = mediaan weergaven per dag van de top 30
  klein  = video's van kanalen < 50k abonnees met > 100k weergaven (Shorts) of > 30k weergaven (lang): nieuwkomers maken kans
  groot  = video's van kanalen > 1 mln abonnees (zware concurrentie)
  score  = vraag x (1 + klein) / wortel(1 + groot)
De uitslag komt bovenaan het blok "## Niche-scan (automatisch)" in het STUDIO-ADVIES.md van elk kanaal. De automaten lezen dat
en de Studio-ronde maakt er "Vaste lessen" van. Kosten: ±102 quota-punten per niche (±26 niches ≈ 2.700 van de 10.000 per dag).
Draait maandag 09:30 NL (net na de quota-reset van 09:00 NL), Taakplanner "Niche-scan alle kanalen".

  python tools/niche_scan_kanalen.py            # scannen, schrijven, committen
  python tools/niche_scan_kanalen.py --droog    # alleen tonen
  python tools/niche_scan_kanalen.py --droog --kanaal towns   # één kanaal
"""
import datetime as dt, os, re, statistics, sys
from pathlib import Path
import requests

HIER = Path(__file__).resolve().parent
REPO = HIER.parent
API = "https://www.googleapis.com/youtube/v3"
S, L = "short", "lang"
KANALEN = {
    "Market Doodle": ("kanalen/marketdoodle/STUDIO-ADVIES.md", [
        (S, "What if (animatie)", "what if animation"), (S, "What if met geld", "what if you had money animation"),
        (S, "What if game in het echt", "what if game real life animation"), (S, "What if superkracht", "what if you had a superpower"),
        (S, "What if de wereld", "what if the world animation"), (S, "What if dieren", "what if animals could animation"),
        (L, "What if (lang)", "what if animation explained"), (L, "What if scenario lang", "what would happen if")]),
    "BlackswanVault": ("kanalen/blackswanvault/STUDIO-ADVIES.md", [
        (S, "Beursnieuws", "stock market news"), (S, "AI-bubbel", "AI bubble stocks"), (S, "Elon Musk geld", "elon musk money"),
        (S, "Nvidia", "nvidia stock"), (S, "Bitcoin", "bitcoin price")]),
    "Sleep Archives": ("stories/STUDIO-ADVIES.md", [
        (L, "History for sleep", "history for sleep"), (L, "Boring history", "boring history for sleep"),
        (L, "Oudheid voor het slapen", "ancient history sleep documentary"), (L, "Middeleeuwen voor het slapen", "medieval life for sleep"),
        (L, "Kerst-geschiedenis", "christmas history sleep"), (L, "Slaapverhalen geschiedenis", "bedtime history stories")]),
    "Odd Little Towns": ("kanalen/oddlittletowns/STUDIO-ADVIES.md", [
        (S, "In this town, everyone", "in this town everyone"), (S, "In this town ... except me", "in this town except me"),
        (S, "In this town game-hype", "in this town gta 6"), (S, "In this town gekke regel", "in this town you have to"),
        (S, "In this town geld", "in this town money"),
        (L, "In this town (lang)", "in this town story animation"), (L, "Blokverhaal lang", "animated story compilation town")]),
    "How Is That Possible?": ("kanalen/geldverhaal/STUDIO-ADVIES.md", [
        (S, "Why are ... (uitleg)", "why are explained animation"), (S, "How does ... work", "how does it work animation"),
        (S, "Vliegtuig-weetjes", "airplane facts explained"), (S, "Alledaagse mysteries", "everyday things explained"),
        (S, "Wetenschap kort", "science explained shorts"),
        (L, "Uitleg lang", "things you never noticed explained"), (L, "How it works lang", "how it works documentary animation")]),
}


def token():
    r = requests.post("https://oauth2.googleapis.com/token", data={"client_id": os.environ["YT_CLIENT_ID"],
                      "client_secret": os.environ["YT_CLIENT_SECRET"], "refresh_token": os.environ["YT_REFRESH_TOKEN_ALTERAQON"],
                      "grant_type": "refresh_token"}, timeout=60)
    r.raise_for_status()
    return r.json()["access_token"]


def scan(H, soort, q):
    na = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=14)).strftime("%Y-%m-%dT%H:%M:%SZ")
    s = requests.get(f"{API}/search", params={"part": "id", "q": q, "type": "video", "publishedAfter": na, "order": "viewCount",
                     "maxResults": 50, "relevanceLanguage": "en", "regionCode": "US",
                     "videoDuration": "short" if soort == S else "long" if "sleep" in q or "history" in q else "medium"},
                     headers=H, timeout=60).json()
    ids = [i["id"]["videoId"] for i in s.get("items", [])]
    if not ids:
        return None
    vs = requests.get(f"{API}/videos", params={"part": "statistics,snippet", "id": ",".join(ids)}, headers=H, timeout=60).json().get("items", [])
    chs = list({v["snippet"]["channelId"] for v in vs})
    subs = {c["id"]: int(c["statistics"].get("subscriberCount", 0) or 0) for c in requests.get(
        f"{API}/channels", params={"part": "statistics", "id": ",".join(chs[:50])}, headers=H, timeout=60).json().get("items", [])}
    nu, rij = dt.datetime.now(dt.timezone.utc), []
    for v in vs:
        d = max(0.5, (nu - dt.datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))).total_seconds() / 86400)
        w = int(v["statistics"].get("viewCount", 0))
        rij.append((w / d, w, subs.get(v["snippet"]["channelId"], 0), v["snippet"]["title"]))
    rij.sort(reverse=True)
    grens = 100_000 if soort == S else 30_000
    vraag = statistics.median([r[0] for r in rij[:30]])
    klein = [r for r in rij if r[2] < 50_000 and r[1] > grens]
    groot = sum(1 for r in rij if r[2] > 1_000_000)
    return {"vraag": vraag, "klein": klein, "groot": groot, "score": vraag * (1 + len(klein)) / (1 + groot) ** 0.5, "top": rij[:2]}


def k(n):
    return f"{n / 1000:.0f}k" if n >= 1000 else f"{n:.0f}"


def main():
    droog = "--droog" in sys.argv
    H = {"Authorization": "Bearer " + token()}
    datum = dt.date.today().isoformat()
    paden = []
    alleen = sys.argv[sys.argv.index('--kanaal') + 1] if '--kanaal' in sys.argv else None
    for kanaal, (bestand, niches) in KANALEN.items():
        if alleen and alleen.lower() not in kanaal.lower():
            continue
        uit = []
        for soort, naam, q in niches:
            try:
                r = scan(H, soort, q)
            except Exception as e:
                print(kanaal, naam, "fout:", e); continue
            if r:
                uit.append((soort, naam, r))
        uit.sort(key=lambda x: -x[2]["score"])
        regels = [f"### Scan {datum} (laatste 14 dagen, VS/Engels; hoogste score = meeste kijkers en nieuwkomers maken kans)", "",
                  "| Soort | Niche | Weergaven/dag (mediaan top 30) | Kleine kanalen die winnen | Grote kanalen | Voorbeeld |", "|---|---|---|---|---|---|"]
        for soort, naam, r in uit:
            vb = (r["klein"] or r["top"])[0]
            regels.append(f"| {soort} | {naam} | {k(r['vraag'])} | {len(r['klein'])} | {r['groot']} | {vb[3][:60].replace('|', '/')} ({k(vb[1])}) |")
        if uit:
            regels += ["", f"**Beste nu:** {uit[0][1]} ({uit[0][0]})" + (f", daarna {uit[1][1]} ({uit[1][0]})" if len(uit) > 1 else "")
                       + f". **Zwakst:** {uit[-1][1]}. Kies onderwerpen eerst uit de beste niches; de Studio-ronde zet dit om in Vaste lessen.", ""]
        blok = "\n".join(regels)
        print(f"\n== {kanaal}\n{blok}")
        if droog:
            continue
        p = REPO / bestand
        t = p.read_text(encoding="utf-8")
        kop = "## Niche-scan (automatisch)"
        if kop in t:
            i = t.index(kop) + len(kop)
            t = t[:i] + "\n" + blok + t[i:]
        else:
            m = re.search(r"\n## ", t)
            i = m.start() if m else len(t)
            t = t[:i] + f"\n\n{kop}\n" + blok + t[i:]
        p.write_text(t, encoding="utf-8")
        paden.append(p)
    if paden and not droog:
        sys.path.insert(0, str(HIER))
        from gitveilig import bewaar
        bewaar(paden, f"niche-scan alle kanalen {datum} (Shorts + lang)")


if __name__ == "__main__":
    main()
