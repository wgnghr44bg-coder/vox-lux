"""Past traag.txt (TRAAG per regel voor stem.py) aan op de fouten in tempo.out (tempowachter). 4 dec 2026, lange video."""
import re
oud = dict((int(a), float(b)) for a, b in (x.split(':') for x in open('traag.txt').read().split(',') if x))
per = {}
for r in open('tempo.out', encoding='utf-8'):
    m = re.match(r"regel (\d+) \((\w+)\): zin te (snel|traag), (\d+)", r)
    if m: per.setdefault(int(m.group(1)), []).append((m.group(3), int(m.group(4))))
    m = re.match(r"regel (\d+) \((\w+)\): (\d+) woorden/min \(max", r)
    if m: per.setdefault(int(m.group(1)), []).append(('snel', int(m.group(3))))
    m = re.match(r"regel (\d+) \((\w+)\): korte", r)
    if m: per.setdefault(int(m.group(1)), []).append(('kort', 0))
    m = re.match(r"regel (\d+) \(N\): tempo-SPRONG (\d+) -> (\d+)", r)
    if m:
        a, b = int(m.group(2)), int(m.group(3))
        if b > 205: per.setdefault(int(m.group(1)), []).append(('snel', b))
        elif b < 165: per.setdefault(int(m.group(1)), []).append(('traag', b))
nieuw = dict(oud)
for i, v in per.items():
    sn = [w for s, w in v if s == 'snel']; tr = [w for s, w in v if s == 'traag']; f = 1.0
    if sn: f = min(f, 195 / max(sn))
    if any(s == 'kort' for s, _ in v): f = min(f, 0.85)
    if tr and not sn: f = max(f, 178 / min(tr))
    nieuw[i] = round(max(0.5, min(1.45, oud.get(i, 1.0) * f)), 2); print(i, v, '->', nieuw[i])
open('traag.txt', 'w').write(",".join(f"{k}:{v}" for k, v in sorted(nieuw.items())))
