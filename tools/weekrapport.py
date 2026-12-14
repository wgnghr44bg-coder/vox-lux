"""Wekelijks groeirapport als PDF (eigenaar 1 dec 2026: "weekelijks een rapportage over de groei van de kanalen op beide platformen,
netjes en overzichtelijk in pdf"). Alleen echte cijfers: YouTube Data + Analytics API (5 kanalen), TikTok uit docs/studio/tiktok.json
(uitgelezen uit TikTok Studio), lessen uit kanalen/VIDEOREGISTER.jsonl en STUDIO-ADVIES.md.

  python tools/weekrapport.py              -> kanalen/rapporten/weekrapport-<jaar>-W<week>.pdf (+ .html)
Maakt de PDF met headless Chrome (geen extra pakketten nodig).
"""
import datetime as dt, html, json, re, subprocess, sys, tempfile
from pathlib import Path
import requests

HIER = Path(__file__).resolve().parent; REPO = HIER.parent
sys.path.insert(0, str(HIER))
from online_melder import token
import videoregister as vr

API = "https://www.googleapis.com/youtube/v3"; REPORTS = "https://youtubeanalytics.googleapis.com/v2/reports"
KAN = [("doodle", "Market Doodle", "YT_REFRESH_TOKEN_ALTERAQON", "#4cc9f0", "marketdoodle"),
       ("swan", "BlackswanVault", "YT_WHATIF_REFRESH_TOKEN", "#ef5350", "blackswan-vault"),
       ("sleep", "Sleep Archives", "YT_REFRESH_TOKEN", "#9575cd", None),
       ("towns", "Odd Little Towns", "file:.yt-oddtowns.json", "#ffb74d", "oddlittletowns"),
       ("how", "How Is That Possible?", "file:.yt-altena.json", "#81c784", "geldverhaal"),
       ("history", "History Was Rough", "file:.yt-historyrough.json", "#c0392b", "historywasrough")]
ADVIES = {"doodle": "kanalen/marketdoodle/STUDIO-ADVIES.md", "swan": "kanalen/blackswanvault/STUDIO-ADVIES.md", "sleep": "stories/STUDIO-ADVIES.md",
          "towns": "kanalen/oddlittletowns/STUDIO-ADVIES.md", "how": "kanalen/geldverhaal/STUDIO-ADVIES.md",
          "history": "kanalen/historywasrough/STUDIO-ADVIES.md"}
TT = {"doodle": "@marketdoodle", "swan": "@blackswanvault", "towns": "@theoddlittletowns", "uitleg": "@howisthatpossible_hq", "history": "@glowtunnelasmr"}
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
e = html.escape


def nl(n, dec=0):
    """Getal met punt als duizendtal-teken (NL)."""
    t = f"{n:,.{dec}f}"
    return t.replace(",", "X").replace(".", ",").replace("X", ".")


def rap(H, s, t, **p):
    r = requests.get(REPORTS, headers=H, timeout=60, params={"ids": "channel==MINE", "startDate": s.isoformat(), "endDate": t.isoformat(), **p})
    if r.status_code != 200: return []
    b = r.json(); n = [c["name"] for c in b.get("columnHeaders", [])]
    return [dict(zip(n, x)) for x in b.get("rows", [])]


def pct(a, b):
    return None if not b else 100 * (a - b) / b


def pijl(v, eenheid="%"):
    if v is not None and abs(v) >= 1000: v = round(v)
    if v is None: return '<span class="grijs">nieuw</span>'
    k = "op" if v > 0 else "neer" if v < 0 else "grijs"
    return f'<span class="{k}">{"▲" if v > 0 else "▼" if v < 0 else "■"} {v:+.1f}{eenheid}</span>'


def mmss(s):
    s = int(round(s or 0)); return f"{s // 60}:{s % 60:02d}"


def data():
    eind = dt.date.today() - dt.timedelta(days=1)          # Analytics loopt ±1 dag achter
    w0 = eind - dt.timedelta(days=6); v0 = w0 - dt.timedelta(days=7); s6 = eind - dt.timedelta(days=41)
    yt = []
    for k, naam, env, kleur, _ in KAN:
        try:
            H = {"Authorization": "Bearer " + token(env)}
            ch = requests.get(f"{API}/channels", params={"part": "statistics", "mine": "true"}, headers=H, timeout=60).json()["items"][0]["statistics"]
            m = (rap(H, w0, eind, metrics="views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,subscribersLost") or [{}])[0]
            p = (rap(H, v0, w0 - dt.timedelta(days=1), metrics="views,subscribersGained") or [{}])[0]
            dag = rap(H, s6, eind, dimensions="day", metrics="views,subscribersGained")
            top = rap(H, w0, eind, dimensions="video", metrics="views,averageViewPercentage", sort="-views", maxResults="5")
            if top:
                ids = ",".join(t["video"] for t in top)
                tit = {v["id"]: v["snippet"]["title"] for v in requests.get(f"{API}/videos", params={"part": "snippet", "id": ids}, headers=H, timeout=60).json().get("items", [])}
                for t in top: t["titel"] = tit.get(t["video"], t["video"]); t["kanaal"] = naam
            weken = [0] * 6; abow = [0] * 6
            for d in dag:
                i = (dt.date.fromisoformat(d["day"]) - s6).days // 7
                if 0 <= i < 6: weken[i] += int(d["views"]); abow[i] += int(d["subscribersGained"])
            yt.append(dict(k=k, naam=naam, kleur=kleur, abo=int(ch.get("subscriberCount", 0)), views=int(m.get("views", 0) or 0),
                           views_vorig=int(p.get("views", 0) or 0), abo_bij=int(m.get("subscribersGained", 0) or 0) - int(m.get("subscribersLost", 0) or 0),
                           abo_vorig=int(p.get("subscribersGained", 0) or 0), uren=(m.get("estimatedMinutesWatched", 0) or 0) / 60,
                           kijktijd=m.get("averageViewDuration", 0) or 0, procent=m.get("averageViewPercentage", 0) or 0, weken=weken, abow=abow, top=top))
        except Exception as ex:
            yt.append(dict(k=k, naam=naam, kleur=kleur, fout=type(ex).__name__))
    reg = vr.lees()
    gepubliceerd = sum(1 for r in reg if r.get("platform", "youtube") == "youtube" and r.get("datum", "")[:10] >= w0.isoformat())
    tt = []
    try:
        tj = json.loads((REPO / "docs/studio/tiktok.json").read_text(encoding="utf-8"))
        for k, acc in TT.items():
            d = tj.get(k) or {}; vs = d.get("videos", [])
            week = [v for v in vs if w0.isoformat() <= (v.get("tijd") or "")[:10] <= eind.isoformat()]
            tt.append(dict(k=k, acc=acc, week_videos=week, views=sum(v.get("views", 0) for v in vs), views_week=sum(v.get("views", 0) for v in week),
                           likes=sum(v.get("likes", 0) for v in vs), n=len(vs), n_week=len(week), bij=(d.get("bijgewerkt") or "")[:10],
                           top=max(vs, key=lambda v: v.get("views", 0)) if vs else None))
    except Exception:
        pass
    return dict(eind=eind, w0=w0, s6=s6, yt=yt, tt=tt, reg=reg, gepubliceerd=gepubliceerd)


def lijngrafiek(yt, s6):
    W, Hh, L, B = 560, 210, 50, 30
    tot = [sum(c.get("weken", [0] * 6)[i] for c in yt) for i in range(6)]
    abo = [sum(c.get("abow", [0] * 6)[i] for c in yt) for i in range(6)]
    mv, ma = max(tot) or 1, max(abo) or 1
    x = lambda i: L + i * (W - L - 40) / 5
    y1 = lambda v: 15 + (Hh - B - 15) * (1 - v / mv); y2 = lambda v: 15 + (Hh - B - 15) * (1 - v / ma)
    pv = " ".join(f"{x(i):.0f},{y1(v):.0f}" for i, v in enumerate(tot)); pa = " ".join(f"{x(i):.0f},{y2(v):.0f}" for i, v in enumerate(abo))
    lab = "".join(f'<text x="{x(i):.0f}" y="{Hh - 8}" class="as">W{(s6 + dt.timedelta(days=7 * i)).isocalendar()[1]}</text>' for i in range(6))
    pt = "".join(f'<circle cx="{x(i):.0f}" cy="{y1(v):.0f}" r="4" fill="#fff" stroke="#2563eb" stroke-width="2.5"/><text x="{x(i):.0f}" y="{y1(v) - 9:.0f}" class="wa">{nl(v)}</text>' for i, v in enumerate(tot))
    pa2 = "".join(f'<circle cx="{x(i):.0f}" cy="{y2(v):.0f}" r="4" fill="#fff" stroke="#8b5cf6" stroke-width="2.5"/>' for i, v in enumerate(abo))
    grid = "".join(f'<line x1="{L}" x2="{W - 30}" y1="{15 + (Hh - B - 15) * f}" y2="{15 + (Hh - B - 15) * f}" stroke="#e5e7eb"/>' for f in (0, .25, .5, .75, 1))
    return (f'<svg viewBox="0 0 {W} {Hh}" class="grafiek">{grid}<polygon points="{L},{Hh - B} {pv} {x(5):.0f},{Hh - B}" fill="#2563eb18"/>'
            f'<polyline points="{pv}" fill="none" stroke="#2563eb" stroke-width="3"/><polyline points="{pa}" fill="none" stroke="#8b5cf6" stroke-width="3" stroke-dasharray="6 4"/>'
            f'{pt}{pa2}{lab}<text x="{L - 6}" y="20" class="as" text-anchor="end">{nl(mv)}</text><text x="{W - 26}" y="20" class="as" fill="#8b5cf6">{ma} abo</text></svg>')


def donut(a, b):
    t = (a + b) or 1; f = a / t; import math
    x, y = 70 + 55 * math.sin(2 * math.pi * f), 70 - 55 * math.cos(2 * math.pi * f)
    groot = 1 if f > .5 else 0
    boog = f'<path d="M70 15 A55 55 0 {groot} 1 {x:.1f} {y:.1f}" fill="none" stroke="#ef4444" stroke-width="22"/>' if 0 < f < 1 else ""
    return (f'<svg viewBox="0 0 140 140" class="donut"><circle cx="70" cy="70" r="55" fill="none" stroke="#14b8a6" stroke-width="22"/>'
            f'{boog if f < 1 else "<circle cx=70 cy=70 r=55 fill=none stroke=#ef4444 stroke-width=22 />"}<text x="70" y="68" class="dt">{nl(t)}</text><text x="70" y="86" class="dl">views (week)</text></svg>')


def inzichten(d):
    yt = [c for c in d["yt"] if "fout" not in c]; uit, adv = [], []
    groei = [(pct(c["views"], c["views_vorig"]), c) for c in yt if c["views_vorig"]]
    if groei:
        g, c = max(groei, key=lambda x: x[0]); uit.append(f"Sterkste groei in views: <b>{e(c['naam'])}</b> ({nl(g)}% erbij t.o.v. vorige week).")
    if yt:
        c = max(yt, key=lambda c: c["procent"]); uit.append(f"Beste kijkduur: <b>{e(c['naam'])}</b>, kijkers zien gemiddeld {c['procent']:.0f}% van een video.")
        c = max(yt, key=lambda c: c["abo_bij"]); uit.append(f"Meeste nieuwe abonnees: <b>{e(c['naam'])}</b> ({c['abo_bij']:+d}).")
    rs = [r for r in d["reg"] if r.get("m48") and not r["m48"].get("weinig_data") and r["m48"].get("abo_per_1000") is not None]
    if rs:
        r = max(rs, key=lambda r: r["m48"]["abo_per_1000"]); uit.append(f"Beste video voor kanaalgroei: <b>{e(r.get('titel','')[:60])}</b> ({r['m48']['abo_per_1000']} abonnees per 1.000 views).")
    sh = [r["m48"]["ret_3s"] for r in d["reg"] if r.get("soort") == "short" and r.get("m48", {}).get("ret_3s") and not r["m48"].get("weinig_data")]
    if sh: uit.append(f"Shorts: gemiddeld blijft {sum(sh) / len(sh):.0f}% na de eerste 3 seconden ({len(sh)} Shorts gemeten).")
    for k, naam, *_ in KAN:
        try:
            t = (REPO / ADVIES[k]).read_text(encoding="utf-8")
            blok = t.split("## Vaste lessen", 1)[1] if "## Vaste lessen" in t else ""
            les = next((re.sub(r"^\s*[-\d.]+\s*", "", l).strip() for l in blok.splitlines()[1:12] if re.match(r"^\s*(\d+\.|-)\s+\S", l)), None)
            if les: adv.append(f"<b>{e(naam)}:</b> {e(re.sub(r'[*_`#]', '', les)[:130])}")
        except Exception:
            pass
    return uit, adv


def maak_html(d):
    yt = [c for c in d["yt"] if "fout" not in c]
    v, vv = sum(c["views"] for c in yt), sum(c["views_vorig"] for c in yt)
    ab, abv = sum(c["abo_bij"] for c in yt), sum(c["abo_vorig"] for c in yt)
    ttw = sum(t["views_week"] for t in d["tt"]); uren = sum(c["uren"] for c in yt)
    kt = (sum(c["kijktijd"] * c["views"] for c in yt) / v) if v else 0
    wk = d["eind"].isocalendar()
    rows = "".join(f'<tr><td><span class="bol" style="background:{c["kleur"]}"></span>{e(c["naam"])}</td><td>{nl(c["views"])}</td><td>{pijl(pct(c["views"], c["views_vorig"]))}</td>'
                   f'<td>{c["abo_bij"]:+d}</td><td>{nl(c["abo"])}</td><td>{c["procent"]:.0f}%</td><td>{mmss(c["kijktijd"])}</td></tr>' if "fout" not in c else
                   f'<tr><td>{e(c["naam"])}</td><td colspan="6" class="grijs">niet te meten ({c["fout"]})</td></tr>' for c in d["yt"])
    trows = "".join(f'<tr><td>{e(t["acc"])}</td><td>{nl(t["views_week"])}</td><td>{t["n_week"]}</td><td>{nl(t["views"])}</td><td>{nl(t["likes"])}</td><td>{t["n"]}</td></tr>'
                    for t in d["tt"])
    tops = sorted([t for c in yt for t in c["top"]], key=lambda t: -int(t["views"]))[:5]
    tt_top = [dict(titel=t["top"]["titel"], kanaal=t["acc"], views=t["top"].get("views", 0), pf="TikTok") for t in d["tt"] if t["top"]]
    alle = sorted([dict(titel=t["titel"], kanaal=t["kanaal"], views=int(t["views"]), pf="YouTube", ret=t.get("averageViewPercentage")) for t in tops] + tt_top,
                  key=lambda x: -x["views"])[:5]
    toprows = "".join(f'<tr><td class="nr">{i + 1}</td><td>{e(x["titel"][:70])}<div class="klein">{e(x["kanaal"])}</div></td>'
                      f'<td><span class="pf {"yt" if x["pf"] == "YouTube" else "tt"}">{x["pf"]}</span></td><td>{nl(x["views"])}</td>'
                      f'<td>{f"{x["ret"]:.0f}%" if x.get("ret") else "–"}</td></tr>' for i, x in enumerate(alle))
    uit, adv = inzichten(d)
    bijgewerkt = min((t["bij"] for t in d["tt"] if t["bij"]), default="?")
    return f"""<!doctype html><html lang="nl"><head><meta charset="utf-8"><title>Groeirapport week {wk[1]}</title><style>
@page {{ size: A4; margin: 10mm }}
body {{ font-family: Segoe UI, Arial, sans-serif; color: #0f172a; margin: 0; font-size: 11px; background: #fff }}
.kop {{ background: #0b1f3a; color: #fff; padding: 14px 18px; border-radius: 12px; display: flex; justify-content: space-between; align-items: center }}
.kop h1 {{ margin: 0; font-size: 24px; letter-spacing: .5px }} .kop .sub {{ opacity: .85; font-size: 12px }}
.week {{ border: 1.5px solid #fff; border-radius: 10px; padding: 6px 12px; text-align: right; font-weight: 600 }}
.kaarten {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 8px; margin: 10px 0 }}
.kaart {{ border: 1px solid #e2e8f0; border-radius: 10px; padding: 8px 10px }} .kaart .l {{ color: #475569; font-size: 10.5px }} .kaart .w {{ font-size: 20px; font-weight: 800 }}
.rij {{ display: grid; grid-template-columns: 1.6fr 1fr; gap: 10px; margin-bottom: 10px }} .rij2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 10px }}
.blok {{ border: 1px solid #e2e8f0; border-radius: 10px; padding: 10px 12px }} h2 {{ font-size: 14px; margin: 0 0 6px }}
.ytb {{ background: #fff5f5 }} .ttb {{ background: #f0fdfa }}
table {{ width: 100%; border-collapse: collapse }} th {{ text-align: left; color: #475569; font-size: 10px; border-bottom: 1px solid #e2e8f0; padding: 3px 4px }}
td {{ padding: 4px; border-bottom: 1px solid #f1f5f9 }} .bol {{ display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 6px }}
.op {{ color: #16a34a; font-weight: 700 }} .neer {{ color: #dc2626; font-weight: 700 }} .grijs {{ color: #94a3b8 }} .klein {{ color: #64748b; font-size: 9.5px }}
.grafiek {{ width: 100%; height: auto }} .as {{ font-size: 10px; fill: #64748b; text-anchor: middle }} .wa {{ font-size: 9px; fill: #2563eb; text-anchor: middle; font-weight: 700 }}
.donut {{ width: 130px }} .dt {{ font-size: 18px; font-weight: 800; text-anchor: middle }} .dl {{ font-size: 9px; fill: #64748b; text-anchor: middle }}
.leg span {{ display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 5px; vertical-align: middle }}
.pf {{ font-size: 9px; padding: 1px 6px; border-radius: 8px; color: #fff }} .pf.yt {{ background: #ef4444 }} .pf.tt {{ background: #111 }} .nr {{ font-weight: 800; width: 16px }}
ul {{ margin: 0; padding-left: 16px }} li {{ margin: 3px 0 }} .voet {{ color: #94a3b8; font-size: 9px; margin-top: 6px }}
</style></head><body>
<div class="kop"><div><h1>CREATOR GROWTH REPORT</h1><div class="sub">Wekelijkse analyse · YouTube (5) &amp; TikTok (4)</div></div>
<div class="week">Week {wk[1]}, {wk[0]}<br><span style="font-weight:400">{d['w0']:%d %b} – {d['eind']:%d %b %Y}</span></div></div>
<div class="kaarten">
<div class="kaart"><div class="l">Views YouTube (week)</div><div class="w">{nl(v)}</div>{pijl(pct(v, vv))} <span class="klein">vs vorige week</span></div>
<div class="kaart"><div class="l">Nieuwe abonnees YouTube</div><div class="w">{ab:+d}</div><span class="klein">vorige week {abv:+d}</span></div>
<div class="kaart"><div class="l">Views TikTok (video's van deze week)</div><div class="w">{nl(ttw)}</div><span class="klein">stand {bijgewerkt}</span></div>
<div class="kaart"><div class="l">Gepubliceerd YouTube</div><div class="w">{d['gepubliceerd']}</div><span class="klein">video's deze week</span></div>
<div class="kaart"><div class="l">Kijktijd YouTube</div><div class="w">{nl(uren,1)} u</div><span class="klein">gem. {mmss(kt)} per view</span></div>
</div>
<div class="rij"><div class="blok"><h2>Totale groei YouTube (6 weken)</h2><div class="leg klein"><span style="background:#2563eb"></span>Views per week &nbsp; <span style="background:#8b5cf6"></span>Nieuwe abonnees per week</div>{lijngrafiek(yt, d['s6'])}</div>
<div class="blok" style="text-align:center"><h2>Views per platform (week)</h2>{donut(v, ttw)}<div class="leg klein"><span style="background:#ef4444"></span>YouTube {nl(v)} &nbsp; <span style="background:#14b8a6"></span>TikTok {nl(ttw)}</div><div class="klein">TikTok = views van video's die deze week geplaatst zijn</div></div></div>
<div class="rij2"><div class="blok ytb"><h2>YouTube-kanalen (5)</h2><table><tr><th>Kanaal</th><th>Views</th><th>Groei</th><th>Abo +/-</th><th>Abo totaal</th><th>Bekeken</th><th>Kijktijd</th></tr>{rows}</table></div>
<div class="blok ttb"><h2>TikTok-kanalen (4)</h2><table><tr><th>Account</th><th>Views (nieuw)</th><th>Video's</th><th>Views totaal</th><th>Likes</th><th>Totaal</th></tr>{trows}</table>
<div class="voet">TikTok-cijfers uit TikTok Studio, stand {bijgewerkt}. Volgers en kijktijd volgen uit de maandag-ronde.</div></div></div>
<div class="rij2"><div class="blok"><h2>🏆 Top 5 video's van de week</h2><table><tr><th>#</th><th>Video</th><th>Platform</th><th>Views</th><th>Bekeken</th></tr>{toprows}</table></div>
<div class="blok"><h2>Belangrijkste inzichten</h2><ul>{''.join(f'<li>{x}</li>' for x in uit) or '<li>Nog te weinig data.</li>'}</ul></div></div>
<div class="blok"><h2>🎯 Wat we volgende week toepassen (vaste lessen per kanaal)</h2><ul>{''.join(f'<li>{x}</li>' for x in adv) or '<li>Nog geen vaste lessen.</li>'}</ul></div>
<div class="voet">Gemaakt op {dt.datetime.now():%d-%m-%Y %H:%M} uit YouTube Data/Analytics API, TikTok Studio en het videoregister. Analytics loopt ±1 dag achter; daarom eindigt de week op {d['eind']:%d-%m}. Niet beschikbaar via de API: terugkerende kijkers en swiped away.</div>
</body></html>"""


def main():
    d = data(); h = maak_html(d)
    wk = d["eind"].isocalendar(); uit = REPO / "kanalen/rapporten"; uit.mkdir(parents=True, exist_ok=True)
    naam = f"weekrapport-{wk[0]}-W{wk[1]:02d}"
    hp = uit / f"{naam}.html"; hp.write_text(h.replace(",", ",") if False else h, encoding="utf-8")
    pdf = uit / f"{naam}.pdf"
    with tempfile.TemporaryDirectory() as prof:
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={prof}", "--no-pdf-header-footer",
                        f"--print-to-pdf={pdf}", hp.as_uri()], capture_output=True, timeout=180)
    print(pdf if pdf.exists() else "PDF mislukt")


if __name__ == "__main__":
    main()
