"""HOUDINGWACHTER (eigenaar 3 dec 2026: "hij doet de hele tijd dezelfde houding ... zorg dat de beelden realistisch blijven, ook daar een wachter voor").
Leest de render-log van een Remotion-video met 3D-mensen (render met --log=verbose > log.txt; elke <Mens> logt HOUDING|naam|t|x,y,z,...)
en meldt elk stuk van >= MIN_S seconden waarin een persoon (hoofd, handen, voeten) minder dan DREMPEL_CM beweegt.
Gebruik:  python tools/houdingwachter.py log.txt [--min 1.5] [--cm 2.0]
Uitkomst: 'HOUDINGWACHTER: OK' of per persoon de stille stukken + exit-code 1."""
import re, sys, math, collections, argparse
ap = argparse.ArgumentParser(); ap.add_argument("log"); ap.add_argument("--min", type=float, default=1.5); ap.add_argument("--cm", type=float, default=2.0)
a = ap.parse_args()
data = collections.defaultdict(dict)
for line in open(a.log, encoding="utf-8", errors="ignore"):
    m = re.search(r"HOUDING\|([^|]+)\|([\d.]+)\|([-\d.,]+)", line)
    if m: data[m.group(1)][float(m.group(2))] = [float(x) for x in m.group(3).split(",") if x]
fout = False
for naam, rij in data.items():
    ts = sorted(rij); stil = []; i = 0
    while i < len(ts):
        j = i
        while j + 1 < len(ts):
            a0, b1 = rij[ts[i]], rij[ts[j + 1]]
            if len(a0) != len(b1): break
            d = max(math.dist(a0[k:k + 3], b1[k:k + 3]) for k in range(0, len(a0), 3))
            if d > a.cm: break
            j += 1
        if ts[j] - ts[i] >= a.min: stil.append((ts[i], ts[j])); i = j + 1
        else: i += 1
    if stil:
        fout = True
        print(f"HOUDINGWACHTER: {naam} staat stil: " + ", ".join(f"{x:.1f}-{y:.1f}s" for x, y in stil))
if not data: print("HOUDINGWACHTER: geen HOUDING-regels gevonden (render met --log=verbose en geef <Mens> een naam)"); sys.exit(2)
if not fout: print(f"HOUDINGWACHTER: OK ({len(data)} personen, niemand staat >= {a.min}s stil)")
sys.exit(1 if fout else 0)
