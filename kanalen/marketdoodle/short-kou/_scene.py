# ---------- frame ----------
def frame(t):
    t_b = min(t, Z[-1][1] + 1.2)
    sc = scene(t_b); n = sc["naam"]; nu = nu_i(t_b); bgn = BGN[n]
    img = bg(bgn).copy(); WACHT.begin("r-kou-" + bgn, t_b); GEZ.clear(); GEB.clear(); SCHERM.clear(); STAAT.clear(); HUDBOX.clear(); FW.begin(t); BELLEN.clear()
    if n == "slot": img = Image.blend(img, Image.new("RGB", img.size, (10, 14, 50)), 0.5)
    if n == "tuin": STAAT.add("tuin")
    if n == "dak": STAAT.add("dak"); STAAT.add("schoorsteen")
    if n in ("kamer", "slot"): STAAT.add("haard"); STAAT.add("schoorsteen")
    if n == "oprit":
        ax, avl = POS["auto"]; schud = math.sin(t_b * 70) * 6 if T_START <= t_b < T_IJS else 0
        box = ding(img, "auto", ax + schud, avl, POS["auto_breed"], "oprit", naam="auto")
        if T_START <= t_b < T_IJS:
            STAAT.add("auto-schud"); d_ = ImageDraw.Draw(img)                                 # rookwolkje uit de uitlaat
            for k in range(3):
                f = ((t_b - T_START) * 1.5 + k / 3) % 1; rx, ry = box[0] - 20 - f * 120, box[3] - 50 - f * 60; r = 20 + 30 * f
                d_.ellipse((rx - r, ry - r, rx + r, ry + r), fill=(200, 200, 205), outline=(140, 140, 150), width=3)
        if t_b >= T_IJS: ijsblok(img, (box[0] - 30, box[1] - 60, box[2] + 30, box[3] + 10), (t_b - T_IJS) / 0.5, naam="ijsblok")
    if n == "tuin":
        x, vl = POS["boom"]; bb = kerstboom(img, x, vl)
        if t_b >= T_BOOMIJS: ijsblok(img, bb, (t_b - T_BOOMIJS) / 0.5, naam="boomijs")
        sneeuwval(img, t_b)
    if n == "dak":
        x, vl = POS["slee"]; sb = slee(img, x, vl)
        if t_b >= T_SLEE: ijsblok(img, (sb[0] - 20, sb[1] - 40, sb[2] + 20, sb[3] + 10), (t_b - T_SLEE) / 0.5, naam="slee-ijs")
    if n in ("kamer", "slot"):
        vuur(img, t_b); bx_, bvl = POS["bord"]; bord(img, bx_, bvl, vol=t_b < T_ATE)
        if n == "kamer" or t_b >= T_ZAK: zak(img, POS["zak"][0], POS["zak"][1], t_b)
        if n == "kamer" and t_b < Zs(I_SLOT): gedachte(img, t_b)
    if n in ("veranda", "oprit", "dak"): sneeuwval(img, t_b, n=55)   # 23 dec: poort BEWEGING (meer beweging in beeld)
    figs = figuren(n, t_b)
    teken(img, figs, t_b, nu)
    for naam, x, y, s, g, kijk_, loop in figs:
        if naam == "you" and n == "veranda":
            if t_b < Zs(I_COOL):   # 23 dec: mok blijft in de hand tot het eind van zin 1 (momentwachter)
                vast_in(img, "mok", "you", x, y, s, g, 70); STAAT.add("mok")
                hx, hy = rhand("you", x, y, s, g); stoom(img, hx, hy - 50, t_b)
            hx, hy = rhand("you", x, y, s, ("hoek", -20, 150))
            waterboog(img, hx, hy - 30, t_b)
        if naam == "santa": kerstmuts(img, naam, x, y, s, t_b)
        if naam == "santa" and n == "kamer" and T_KLIM <= t_b < T_KLIM + 0.75: STAAT.add("santa-valt")
    voor_camera = img
    img = cam(img, t); FW.einde(voor_camera, CROP[0], bg(bgn))
    LABELS.clear(); cx0, cy0, cx1, cy1 = CROP[0]; zm_ = W / (cx1 - cx0)
    GEZICHTEN[:] = [(k_, ((v[0] - cx0) * zm_, (v[1] + 60 * v[2] - cy0) * zm_, 66 * v[2] * zm_)) for k_, v in GEZ.items()]
    if TEKST_AAN:
        if n != "slot": hud(img, t_b)
        sp = LIJF.get(Z[nu][4]) if nu is not None and Z[nu][4] != "N" else None
        if sp and sp in GEZ: naamlabel(img, sp, t_b)
        for s, x, y, m, kl, sch in koppen_nu(t_b): kop(img, s, x, y, m, kl, sch)
        if t_b >= T_VRAAG: EINDTEKSTEN.add(EIND_VRAAG); SCHERM.append(EIND_VRAAG)
        if t <= Z[-1][1] + 0.3: ondertitel(img, t)
    img = flits(img, t_b)
    WACHT.einde(gezichten={k_: (v[0], v[1] + 60 * v[2], 60 * v[2]) for k_, v in GEZ.items()})
    TW.zie(t, nu_i(t), voorwerpen=list(WACHT.dit_frame) + HUDBOX + [(x_, (0, 0, W, H)) for x_ in ("tuin", "dak", "schoorsteen", "haard", "hud", "mok", "sneeuw") if x_ in STAAT],
           teksten=list(SCHERM), koppen={k_: (v[0], v[1] + 60 * v[2]) for k_, v in GEZ.items()}, gebaren=dict(GEB), crop=CROP[0])
    MW.zie(t, STAAT | {x[0] for x in WACHT.dit_frame} | {f"{k_}:{g_}" for k_, g_ in GEB.items() if isinstance(g_, str)} | {"tekst:" + x for x in SCHERM} | set(GEZ))
    return img

