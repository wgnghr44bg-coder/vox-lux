"""Weekrapport PER KANAAL (eigenaar 1 dec 2026: "ik wil graag alles los van elkaar, dus elk kanaal apart").
Eén PDF per kanaal met YouTube + de TikTok van dat kanaal: kerncijfers, 6-wekengrafiek, video's van de week, inzichten uit het
videoregister en de lessen. Alleen echte cijfers (zelfde bronnen als tools/weekrapport.py).

  python tools/weekrapport_kanaal.py      -> kanalen/rapporten/<jaar>-W<week>/<kanaal>.pdf (5 stuks) en print de paden
"""
import datetime as dt, re, subprocess, sys, tempfile
from pathlib import Path

HIER = Path(__file__).resolve().parent; REPO = HIER.parent
sys.path.insert(0, str(HIER))
from weekrapport import data, nl, pijl, pct, mmss, lijngrafiek, e, ADVIES, CHROME

TTKEY = {"doodle": "doodle", "swan": "swan", "towns": "towns", "how": "uitleg"}
CSS = """@page { size: A4; margin: 10mm } body { font-family: Segoe UI, Arial, sans-serif; color: #0f172a; margin: 0; font-size: 11px }
.kop { color: #fff; padding: 14px 18px; border-radius: 12px; display: flex; justify-content: space-between; align-items: center }
.kop h1 { margin: 0; font-size: 24px } .kop .sub { opacity: .9; font-size: 12px } .week { border: 1.5px solid #fff; border-radius: 10px; padding: 6px 12px; text-align: right; font-weight: 600 }
.kaarten { display: grid; grid-template-columns: repeat(5, 1fr); gap: 8px; margin: 10px 0 } .kaart { border: 1px solid #e2e8f0; border-radius: 10px; padding: 8px 10px }
.kaart .l { color: #475569; font-size: 10.5px } .kaart .w { font-size: 20px; font-weight: 800 } .pl { font-size: 10px; font-weight: 700; margin: 10px 0 4px; color: #475569 }
.rij { display: grid; grid-template-columns: 1.5fr 1fr; gap: 10px; margin-bottom: 10px } .blok { border: 1px solid #e2e8f0; border-radius: 10px; padding: 10px 12px; margin-bottom: 10px }
h2 { font-size: 14px; margin: 0 0 6px } .ytb { background: #fff5f5 } .ttb { background: #f0fdfa }
table { width: 100%; border-collapse: collapse } th { text-align: left; color: #475569; font-size: 10px; border-bottom: 1px solid #e2e8f0; padding: 3px 4px } td { padding: 4px; border-bottom: 1px solid #f1f5f9 }
.op { color: #16a34a; font-weight: 700 } .neer { color: #dc2626; font-weight: 700 } .grijs { color: #94a3b8 } .klein { color: #64748b; font-size: 9.5px }
.grafiek { width: 100%; height: auto } .as { font-size: 10px; fill: #64748b; text-anchor: middle } .wa { font-size: 9px; fill: #2563eb; text-anchor: middle; font-weight: 700 }
.leg span { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 5px; vertical-align: middle }
ul { margin: 0; padding-left: 16px } li { margin: 3px 0 } .voet { color: #94a3b8; font-size: 9px; margin-top: 6px }"""


def lessen(k, kop, n=3):
    try:
        t = (REPO / ADVIES[k]).read_text(encoding="utf-8")
        if kop not in t: return []
        blok = t.split(kop, 1)[1].split("\n## ", 1)[0]
        return [re.sub(r"[*_`#]", "", re.sub(r"^\s*(\d+\.|-)\s*", "", l)).strip()[:170] for l in blok.splitlines()
                if re.match(r"^\s*(\d+\.|-)\s+\S", l)][:n]
    except Exception:
        return []


def kanaal_html(c, t, reg, d):
    k, wk = c["k"], d["eind"].isocalendar()
    rs = [r for r in reg if r.get("kanaal") == k and r.get("platform", "youtube") == "youtube"]
    week = sorted([r for r in rs if d["w0"].isoformat() <= r.get("datum", "")[:10] <= d["eind"].isoformat()], key=lambda r: r.get("datum", ""))
    top = {x["video"]: x for x in c.get("top", [])}
    vrows = ""
    for r in week:
        m = r.get("m48") or {}; a = top.get(r["id"], {})
        vrows += (f'<tr><td>{e(r.get("titel", "")[:62])}<div class="klein">{r.get("datum", "")[:10]} · {r.get("soort", "")} · {int(r.get("lengte_s") or 0)} s</div></td>'
                  f'<td>{nl(int(a.get("views", m.get("views", 0)) or 0))}</td><td>{(str(round(m["pct_bekeken"])) + "%") if m.get("pct_bekeken") is not None else "–"}</td>'
                  f'<td>{(str(round(m["ret_3s"])) + "%") if m.get("ret_3s") else "–"}</td>'
                  f'<td>{(str(m["daling"]["t"]) + " s") if m.get("daling") else "–"}</td><td>{m.get("abo_per_1000", "–")}</td></tr>')
    if not vrows: vrows = '<tr><td colspan="6" class="grijs">Geen nieuwe video\'s deze week.</td></tr>'
    trows = ""
    if t:
        for v in sorted(t["week_videos"], key=lambda v: v.get("tijd", "")):
            trows += f'<tr><td>{e(v.get("titel", "")[:70])}<div class="klein">{(v.get("tijd") or "")[:10]} · {v.get("duur", "?")} s</div></td><td>{nl(v.get("views", 0))}</td><td>{nl(v.get("likes", 0))}</td><td>{v.get("reacties", 0)}</td></tr>'
        if not trows: trows = '<tr><td colspan="4" class="grijs">Geen nieuwe TikToks deze week.</td></tr>'
    # inzichten uit het register
    uit = []
    gemeten = [r for r in rs if r.get("m48") and not r["m48"].get("weinig_data")]
    if gemeten:
        b = max(gemeten, key=lambda r: r["m48"].get("views", 0)); w = min(gemeten, key=lambda r: r["m48"].get("pct_bekeken", 0))
        uit.append(f"Beste video (laatste 30 dagen): <b>{e(b.get('titel', '')[:60])}</b>, {nl(b['m48']['views'])} views, {b['m48'].get('pct_bekeken')}% bekeken.")
        if w is not b: uit.append(f"Laagste kijkduur: <b>{e(w.get('titel', '')[:60])}</b> ({w['m48'].get('pct_bekeken')}% bekeken).")
        r3 = [r["m48"]["ret_3s"] for r in gemeten if r.get("soort") == "short" and r["m48"].get("ret_3s")]
        if r3: uit.append(f"Shorts: na 3 seconden kijkt gemiddeld nog {sum(r3) / len(r3):.0f}% ({len(r3)} Shorts).")
        dl = [r["m48"]["daling"]["t"] for r in gemeten if r["m48"].get("daling")]
        if dl:
            dl.sort(); uit.append(f"Grootste afhaakmoment ligt meestal rond {dl[len(dl) // 2]:.0f} s (mediaan van {len(dl)} video's).")
        ab = [r for r in gemeten if r["m48"].get("abo_per_1000")]
        if ab:
            g = max(ab, key=lambda r: r["m48"]["abo_per_1000"]); uit.append(f"Meeste abonnees per 1.000 views: <b>{e(g.get('titel', '')[:55])}</b> ({g['m48']['abo_per_1000']}).")
    else:
        uit.append("Nog te weinig gemeten video's voor inzichten (minstens 30 views per video nodig).")
    lyt, ltt = lessen(k, "## Vaste lessen"), lessen(k, "## TikTok-lessen")
    ttblok = ""
    if t:
        ttblok = f"""<div class="pl">TIKTOK {e(t['acc'])} (stand {t['bij']})</div><div class="kaarten" style="grid-template-columns:repeat(4,1fr)">
<div class="kaart"><div class="l">Views video's deze week</div><div class="w">{nl(t['views_week'])}</div></div>
<div class="kaart"><div class="l">Nieuwe TikToks</div><div class="w">{t['n_week']}</div></div>
<div class="kaart"><div class="l">Views totaal</div><div class="w">{nl(t['views'])}</div><span class="klein">{t['n']} video's</span></div>
<div class="kaart"><div class="l">Likes totaal</div><div class="w">{nl(t['likes'])}</div></div></div>"""
    tttabel = (f'<div class="blok ttb"><h2>TikTok-video\'s van de week</h2><table><tr><th>Video</th><th>Views</th><th>Likes</th><th>Reacties</th></tr>{trows}</table></div>'
               if t else "")
    return f"""<!doctype html><html lang="nl"><head><meta charset="utf-8"><title>{e(c['naam'])} week {wk[1]}</title><style>{CSS}</style></head><body>
<div class="kop" style="background:linear-gradient(90deg,#0b1f3a,{c['kleur']})"><div><h1>{e(c['naam'])}</h1><div class="sub">Wekelijks groeirapport · YouTube{' + TikTok' if t else ''}</div></div>
<div class="week">Week {wk[1]}, {wk[0]}<br><span style="font-weight:400">{d['w0']:%d %b} – {d['eind']:%d %b %Y}</span></div></div>
<div class="pl">YOUTUBE</div><div class="kaarten">
<div class="kaart"><div class="l">Views (week)</div><div class="w">{nl(c['views'])}</div>{pijl(pct(c['views'], c['views_vorig']))}</div>
<div class="kaart"><div class="l">Abonnees erbij</div><div class="w">{c['abo_bij']:+d}</div><span class="klein">vorige week {c['abo_vorig']:+d}</span></div>
<div class="kaart"><div class="l">Abonnees totaal</div><div class="w">{nl(c['abo'])}</div></div>
<div class="kaart"><div class="l">Gem. bekeken</div><div class="w">{c['procent']:.0f}%</div><span class="klein">{mmss(c['kijktijd'])} per view</span></div>
<div class="kaart"><div class="l">Kijktijd (week)</div><div class="w">{nl(c['uren'], 1)} u</div></div></div>
{ttblok}
<div class="rij"><div class="blok"><h2>YouTube, laatste 6 weken</h2><div class="leg klein"><span style="background:#2563eb"></span>Views per week &nbsp; <span style="background:#8b5cf6"></span>Nieuwe abonnees per week</div>{lijngrafiek([c], d['s6'])}</div>
<div class="blok"><h2>Inzichten</h2><ul>{''.join(f'<li>{x}</li>' for x in uit)}</ul></div></div>
<div class="blok ytb"><h2>YouTube-video's van de week</h2><table><tr><th>Video</th><th>Views</th><th>Bekeken</th><th>Na 3 s</th><th>Afhaken</th><th>Abo/1.000</th></tr>{vrows}</table>
<div class="voet">Bekeken / na 3 s / afhaakmoment / abo per 1.000 views komen uit de meting na 2 dagen (videoregister); nieuwere video's nog zonder meting.</div></div>
{tttabel}
<div class="blok"><h2>🎯 Wat we toepassen</h2><ul>{''.join(f'<li><b>YouTube:</b> {e(x)}</li>' for x in lyt)}{''.join(f'<li><b>TikTok:</b> {e(x)}</li>' for x in ltt)}{'' if (lyt or ltt) else '<li>Nog geen vaste lessen.</li>'}</ul></div>
<div class="voet">Gemaakt {dt.datetime.now():%d-%m-%Y %H:%M} uit YouTube Data/Analytics API, TikTok Studio en het videoregister. Analytics loopt ±1 dag achter. Niet via de API: terugkerende kijkers, swiped away.</div>
</body></html>"""


def main():
    d = data(); wk = d["eind"].isocalendar(); map_ = REPO / f"kanalen/rapporten/{wk[0]}-W{wk[1]:02d}"; map_.mkdir(parents=True, exist_ok=True)
    tt = {t["k"]: t for t in d["tt"]}; paden = []
    for c in d["yt"]:
        if "fout" in c: print("overgeslagen", c["naam"], c["fout"]); continue
        h = kanaal_html(c, tt.get(TTKEY.get(c["k"], "")), d["reg"], d)
        hp = map_ / f"{c['k']}.html"; hp.write_text(h, encoding="utf-8"); pdf = map_ / f"{c['k']}.pdf"
        with tempfile.TemporaryDirectory() as prof:
            subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={prof}", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", hp.as_uri()],
                           capture_output=True, timeout=180)
        paden.append(pdf); print(pdf if pdf.exists() else f"PDF mislukt: {c['k']}")
    return paden


if __name__ == "__main__":
    main()
