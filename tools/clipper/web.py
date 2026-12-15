"""Clip-machine als webpagina (voor de telefoon via Tailscale).

Starten:  python tools/clipper/web.py
Openen:   http://<tailscale-ip>:8765  (telefoon)  of  http://localhost:8765  (pc)
Luistert alleen op localhost en het Tailscale-adres, niet op het thuisnetwerk.
"""
from __future__ import annotations

import html
import json
import re
import subprocess
import sys
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import os

if sys.stdout is None:  # gestart met pythonw (zonder venster)
    sys.stdout = sys.stderr = open(Path.home() / "clips" / "web-server.log", "a", encoding="utf-8")
HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
PYTHON = str(Path(sys.executable).with_name("python.exe"))
import toestemming  # noqa: E402

UIT = Path("C:/Users/rane/clips")
POORT = 8765
bezig: dict[str, subprocess.Popen] = {}
slot = threading.Lock()

CSS = """
*{box-sizing:border-box}body{font-family:system-ui,-apple-system,sans-serif;margin:0;background:#111;color:#eee}
main{max-width:640px;margin:auto;padding:16px}h1{font-size:22px;margin:8px 0 16px}
input,textarea,button,select{font:inherit;width:100%;padding:12px;border-radius:10px;border:1px solid #444;
background:#1c1c1c;color:#eee}button{background:#e5ff00;color:#111;font-weight:700;border:0;margin-top:10px}
.kaart{background:#1c1c1c;border-radius:12px;padding:14px;margin:12px 0}
.GROEN{border-left:6px solid #2ecc71}.ORANJE{border-left:6px solid #f39c12}.ROOD{border-left:6px solid #e74c3c}
.label{font-weight:800;font-size:20px}.GROEN .label{color:#2ecc71}.ORANJE .label{color:#f39c12}
.ROOD .label{color:#e74c3c}small,.zacht{color:#999}a{color:#e5ff00}video{width:100%;max-height:72vh;border-radius:10px;
background:#000;margin-top:8px}pre{white-space:pre-wrap;font-size:12px;color:#aaa;max-height:260px;overflow:auto}
.rij{display:flex;gap:8px}.rij>*{flex:1}
"""


def pagina(titel: str, body: str, ververs: int = 0) -> bytes:
    meta = f'<meta http-equiv="refresh" content="{ververs}">' if ververs else ""
    return (f'<!doctype html><html lang="nl"><head><meta charset="utf-8"><meta name="viewport" '
            f'content="width=device-width,initial-scale=1">{meta}<title>{html.escape(titel)}</title>'
            f'<style>{CSS}</style></head><body><main><h1><a href="/" style="color:#eee;text-decoration:none">'
            f'✂️ Clip-machine</a></h1>{body}</main></body></html>').encode("utf-8")


def e(x) -> str:
    return html.escape(str(x))


def veilig_id(x: str) -> str:
    return re.sub(r"[^\w-]", "_", x)


def draait(vid: str) -> bool:
    p = bezig.get(vid)
    return p is not None and p.poll() is None


def iets_bezig() -> str | None:
    return next((v for v in bezig if draait(v)), None)


def start(link: str, vid: str, aantal: int, reden: str, van: str, tot: str) -> None:
    map_ = UIT / vid
    map_.mkdir(parents=True, exist_ok=True)
    for oud in map_.glob("clip*.mp4"):  # nieuwe ronde: oude clips weg (bron staat nog online)
        oud.unlink()
    args = [PYTHON, "-u", str(HIER / "clipper.py"), link, "--aantal", str(aantal)]
    if reden:
        args += ["--toestemming", reden]
    if van and tot:
        args += ["--van", van, "--tot", tot]
    log = open(map_ / "web.log", "w", encoding="utf-8")
    bezig[vid] = subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT, cwd=str(HIER.parent.parent),
                                  env={**os.environ, "PYTHONIOENCODING": "utf-8"},
                                  creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def leesbaar_log(map_: Path) -> str:
    p = map_ / "web.log"
    if not p.exists():
        return ""
    regels = p.read_text(encoding="utf-8", errors="replace").replace("\r", "\n").splitlines()
    regels = [r for r in regels if r.strip() and "[download]" not in r and "WARNING" not in r]
    return "\n".join(regels[-25:])


class Web(BaseHTTPRequestHandler):
    def log_message(self, *a):  # stil
        pass

    def stuur(self, data: bytes, soort="text/html; charset=utf-8", code=200):
        self.send_response(code)
        self.send_header("Content-Type", soort)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def naar(self, url: str):
        self.send_response(303)
        self.send_header("Location", url)
        self.end_headers()

    # ---------- GET ----------
    def do_GET(self):
        pad = urllib.parse.urlparse(self.path).path
        if pad == "/":
            return self.stuur(self.home())
        m = re.fullmatch(r"/klus/([\w-]+)", pad)
        if m:
            return self.stuur(*self.klus(m.group(1)))
        m = re.fullmatch(r"/bestand/([\w-]+)/(clip\d+\.mp4|beschrijving\.txt)", pad)
        if m:
            return self.bestand(UIT / m.group(1) / m.group(2))
        self.stuur(pagina("Niet gevonden", "<p>Niet gevonden.</p>"), code=404)

    def home(self) -> bytes:
        rij = []
        for d in sorted((p for p in UIT.glob("*") if p.is_dir()), key=lambda p: -p.stat().st_mtime)[:15]:
            t = d / "toestemming.json"
            if not t.exists():
                continue
            info = json.loads(t.read_text(encoding="utf-8"))
            n = len(list(d.glob("clip*.mp4")))
            status = "bezig…" if draait(d.name) else f"{n} clips"
            rij.append(f'<div class="kaart {e(info["uitslag"])}"><a href="/klus/{e(d.name)}">{e(info["titel"])}</a>'
                       f'<br><small>{e(info["kanaal"])} · {status}</small></div>')
        bz = iets_bezig()
        let = f'<p class="zacht">Er loopt nu een klus: <a href="/klus/{e(bz)}">bekijk</a>.</p>' if bz else ""
        return pagina("Clip-machine", f"""
<form method="post" action="/check"><input name="link" placeholder="Plak hier een YouTube-link" required
 inputmode="url"><button>Check of clippen mag</button></form>{let}
<p class="zacht">Groen = mag (met credits). Oranje = eerst nalezen. Rood = niet gebruiken.</p>
<h3>Eerder</h3>{''.join(rij) or '<p class="zacht">Nog niets.</p>'}""")

    def klus(self, vid: str):
        vid = veilig_id(vid)
        map_ = UIT / vid
        t = map_ / "toestemming.json"
        if not t.exists():
            return pagina("?", "<p>Onbekende klus.</p>"), "text/html; charset=utf-8", 404
        info = json.loads(t.read_text(encoding="utf-8"))
        loopt = draait(vid)
        clips = sorted(map_.glob("clip*.mp4"), key=lambda p: int(re.sub(r"\D", "", p.stem) or 0))
        keuze = json.loads((map_ / "keuze.json").read_text(encoding="utf-8")) if (map_ / "keuze.json").exists() else []
        delen = [f'<div class="kaart {e(info["uitslag"])}"><div class="label">{e(info["uitslag"])}</div>'
                 f'{e(info["titel"])}<br><small>{e(info["kanaal"])}</small></div>']
        if loopt:
            delen.append('<div class="kaart"><b>Bezig…</b> <span class="zacht">(5-10 min; deze pagina ververst '
                         f'vanzelf)</span><pre>{e(leesbaar_log(map_))}</pre></div>')
        for i, c in enumerate(clips):
            k = keuze[i] if i < len(keuze) else {}
            delen.append(f'<div class="kaart"><b>Clip {i + 1}</b> <small>{e(k.get("titel", ""))}</small>'
                         f'<br><small class="zacht">{e(k.get("waarom", ""))}</small>'
                         f'<video src="/bestand/{vid}/{c.name}#t=0.5" controls playsinline preload="metadata"></video>'
                         f'<a href="/bestand/{vid}/{c.name}" download>⬇ Download clip {i + 1}</a></div>')
        b = map_ / "beschrijving.txt"
        if b.exists() and not loopt:
            delen.append('<div class="kaart"><b>Beschrijving met credits</b> <small>(credits laten staan!)</small>'
                         f'<textarea rows="6" id="b">{e(b.read_text(encoding="utf-8"))}</textarea>'
                         '<button onclick="navigator.clipboard.writeText(document.getElementById(\'b\').value);'
                         'this.textContent=\'Gekopieerd ✓\'">Kopieer</button></div>')
        if not loopt and not clips:
            fout = leesbaar_log(map_)
            if fout:
                delen.append(f'<div class="kaart"><b>Laatste ronde</b><pre>{e(fout)}</pre></div>')
        if not loopt and info["uitslag"] != "ROOD":
            delen.append(self.maakformulier(info, vid))
        return pagina(info["titel"], "".join(delen), ververs=8 if loopt else 0), "text/html; charset=utf-8", 200

    def maakformulier(self, info: dict, vid: str) -> str:
        reden = ('<input name="reden" placeholder="Waarom mag het toch? (bv. aangemeld bij hun clip-programma)" '
                 'required>' if info["uitslag"] == "ORANJE" else "")
        return f"""<form class="kaart" method="post" action="/maak">
<input type="hidden" name="link" value="{e(info['url'])}"><input type="hidden" name="vid" value="{e(vid)}">
<b>Clips maken</b><div class="rij" style="margin-top:8px"><select name="aantal">
<option>1</option><option>2</option><option selected>3</option><option>4</option><option>5</option></select></div>
<p class="zacht" style="margin:8px 0 4px">Zelf een stuk kiezen? (leeg = de virale stukken zoeken)</p>
<div class="rij"><input name="van" placeholder="van 12:30"><input name="tot" placeholder="tot 13:10"></div>
{reden}<button>Maak clips</button></form>"""

    def bestand(self, p: Path):
        if not p.exists():
            return self.stuur(b"weg", "text/plain", 404)
        grootte = p.stat().st_size
        soort = "video/mp4" if p.suffix == ".mp4" else "text/plain; charset=utf-8"
        bereik = self.headers.get("Range")  # iPhone speelt video alleen af met Range-ondersteuning
        a, b = 0, grootte - 1
        if bereik and (m := re.match(r"bytes=(\d*)-(\d*)", bereik)):
            if m.group(1):
                a = int(m.group(1))
                b = int(m.group(2)) if m.group(2) else b
            elif m.group(2):
                a = grootte - int(m.group(2))
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {a}-{b}/{grootte}")
        else:
            self.send_response(200)
        self.send_header("Content-Type", soort)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(b - a + 1))
        self.end_headers()
        with open(p, "rb") as f:
            f.seek(a)
            rest = b - a + 1
            try:
                while rest > 0:
                    stuk = f.read(min(1 << 20, rest))
                    if not stuk:
                        break
                    self.wfile.write(stuk)
                    rest -= len(stuk)
            except (ConnectionResetError, BrokenPipeError):
                pass

    # ---------- POST ----------
    def do_POST(self):
        lengte = int(self.headers.get("Content-Length", 0))
        v = {k: w[0] for k, w in urllib.parse.parse_qs(self.rfile.read(lengte).decode("utf-8")).items()}
        pad = urllib.parse.urlparse(self.path).path
        if pad == "/check":
            link = v.get("link", "").strip()
            if not re.match(r"https?://", link):
                return self.stuur(pagina("Fout", "<p>Dat is geen link.</p>"))
            try:
                info = toestemming.controleer(link)
            except Exception as ex:  # noqa: BLE001
                return self.stuur(pagina("Fout", f'<div class="kaart ROOD">Kon de video niet lezen: {e(ex)}</div>'))
            vid = veilig_id(info["id"] or "video")
            (UIT / vid).mkdir(parents=True, exist_ok=True)
            (UIT / vid / "toestemming.json").write_text(json.dumps(info, ensure_ascii=False, indent=2),
                                                        encoding="utf-8")
            redenen = "".join(f"<li>{e(r)}</li>" for r in info["redenen"])
            credits = (f'<div class="kaart"><b>Credits voor de beschrijving</b><p>{e(info["credits"])}</p></div>'
                       if info["credits"] else '<div class="kaart ROOD"><b>Niet gebruiken.</b> Kies een andere '
                       'video.</div>')
            form = self.maakformulier(info, vid) if info["uitslag"] != "ROOD" else ""
            return self.stuur(pagina(info["titel"], f"""<div class="kaart {e(info['uitslag'])}">
<div class="label">{e(info['uitslag'])}</div>{e(info['titel'])}<br><small>{e(info['kanaal'])} · licentie:
{e(info['licentie'])}</small><ul>{redenen}</ul></div>{credits}{form}"""))
        if pad == "/maak":
            vid = veilig_id(v.get("vid", ""))
            t = UIT / vid / "toestemming.json"
            if not t.exists() or json.loads(t.read_text(encoding="utf-8"))["uitslag"] == "ROOD":
                return self.stuur(pagina("Nee", '<div class="kaart ROOD">Geen toestemming: niet clippen.</div>'))
            with slot:
                bz = iets_bezig()
                if bz:
                    return self.stuur(pagina("Even wachten", f'<div class="kaart">Er loopt al een klus. '
                                                             f'<a href="/klus/{e(bz)}">Bekijk die</a> en probeer het '
                                                             'daarna opnieuw.</div>'))
                try:
                    aantal = max(1, min(5, int(v.get("aantal", 3))))
                except ValueError:
                    aantal = 3
                start(v.get("link", ""), vid, aantal, v.get("reden", "").strip(), v.get("van", "").strip(),
                      v.get("tot", "").strip())
            return self.naar(f"/klus/{vid}")
        self.stuur(pagina("?", "<p>Onbekend.</p>"), code=404)


def adressen() -> list[str]:
    ips = ["127.0.0.1"]
    try:
        ts = subprocess.run(["tailscale", "ip", "-4"], capture_output=True, text=True, timeout=10).stdout.split()
        ips += [i for i in ts if i]
    except Exception:  # noqa: BLE001
        pass
    return ips


def main() -> None:
    UIT.mkdir(parents=True, exist_ok=True)
    servers = []
    for ip in adressen():
        try:
            s = ThreadingHTTPServer((ip, POORT), Web)
        except OSError as ex:
            print(f"kan niet luisteren op {ip}: {ex}")
            continue
        threading.Thread(target=s.serve_forever, daemon=True).start()
        servers.append(s)
        print(f"Clip-machine: http://{ip}:{POORT}")
    if not servers:
        sys.exit("kon nergens starten")
    threading.Event().wait()


if __name__ == "__main__":
    main()
